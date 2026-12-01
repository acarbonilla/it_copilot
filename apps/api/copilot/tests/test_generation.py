from dataclasses import replace
from unittest.mock import Mock, patch
from uuid import uuid4

from django.db import DatabaseError
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.test import APIClient

from accounts.models import User
from copilot.conversations import create_conversation, submit_question
from copilot.generation import generate_mock, seal_manifest
from copilot.models import CopilotMessage
from copilot.provider import LocalMockAdapter, ProviderAnswer, ProviderUnavailable
from documents.models import ArtifactPublicationGuard
from documents.retrieval import AuthorizedRetrievalCandidate

from .test_conversations import evidence_result


def released():
    retrieval = evidence_result()
    first = replace(retrieval.evidence[0], source_digest="a" * 64)
    second = replace(first, chunk_id=uuid4(), document_id=uuid4(), version_id=uuid4())
    return replace(retrieval, evidence=(first, second))


class GenerationProtocolTests(SimpleTestCase):
    def test_no_evidence_and_no_network(self):
        adapter = LocalMockAdapter()
        with patch("socket.create_connection") as connect:
            with self.assertRaises(ProviderUnavailable):
                adapter.generate(question="reset", evidence=())
            adapter.generate(question="reset", evidence=released().evidence)
        connect.assert_not_called()

    def test_determinism_and_invalid_protocol(self):
        retrieval = released()
        first, second = uuid4(), uuid4()
        result = generate_mock(message_id=first, retrieval=retrieval)
        self.assertEqual(result, generate_mock(message_id=first, retrieval=retrieval))
        self.assertEqual(result[0], retrieval.evidence[0].text)
        own_id = result[1][0]["id"]
        other_id = generate_mock(message_id=second, retrieval=retrieval)[1][0]["id"]
        for invalid in (
            object(), ProviderAnswer("", (own_id,)), ProviderAnswer("x" * 8001, (own_id,)),
            ProviderAnswer("x", ()), ProviderAnswer("x", (own_id, own_id)),
            ProviderAnswer("x", (other_id,)), ProviderAnswer("x", (1,)),
        ):
            with self.subTest(response=invalid):
                adapter = Mock(**{"generate.return_value": invalid})
                content, citations, manifest = generate_mock(
                    message_id=first, retrieval=retrieval, adapter=adapter,
                )
                self.assertEqual(content, "")
                self.assertIsNone(manifest)
                self.assertEqual(len(citations), 2)


@override_settings(COPILOT_GENERATION_MODE="mock")
class GenerationPersistenceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        ArtifactPublicationGuard.objects.get_or_create(pk=1, defaults={"singleton": True})

    def test_controlled_failure_and_unsupported_mode(self):
        owner = User.objects.create_user("fallback@example.test", None, it_role=User.ITRole.IT_MEMBER)
        conversation = create_conversation(actor=owner)
        kwargs = {"actor": owner, "conversation_id": conversation.pk, "question": "reset"}
        with patch("copilot.conversations.retrieve_authorized_evidence", return_value=released()):
            adapter = Mock(**{"generate.return_value": object()})
            fallback = submit_question(**kwargs, provider=adapter).assistant_message
            self.assertEqual((fallback.generation_mode, fallback.content, fallback.generation_evidence),
                             ("MOCK", "", None))
            self.assertEqual(len(fallback.citations), 2)
            with override_settings(COPILOT_GENERATION_MODE="unknown"):
                disabled = submit_question(**kwargs).assistant_message
            self.assertEqual((disabled.generation_mode, disabled.content), ("DISABLED", ""))

    def test_full_history_reuses_verification_only_within_request(self):
        owner = User.objects.create_user("history@example.test", None, it_role=User.ITRole.IT_MEMBER)
        conversation = create_conversation(actor=owner)
        released_fixed = released()
        rows = []
        for _ in range(50):
            rows.append(CopilotMessage(conversation=conversation, role="USER", content="question"))
            answer = CopilotMessage(conversation=conversation, role="ASSISTANT",
                                    generation_mode="MOCK", grounding_status="REFERENCES",
                                    provider_status="DISABLED")
            answer.content, answer.citations, sources = generate_mock(
                message_id=answer.pk, retrieval=released_fixed,
            )
            answer.generation_evidence = seal_manifest(answer, sources)
            rows.append(answer)
        CopilotMessage.objects.bulk_create(rows)
        client = APIClient()
        client.force_login(owner)

        def release(*, actor, candidates, materialize):
            self.assertEqual(len(candidates), 2)
            return materialize([
                AuthorizedRetrievalCandidate(c.document_id, c.version_id, c.digest, "Source", 1)
                for c in candidates
            ])

        path = f"/api/v1/copilot/conversations/{conversation.pk}"
        with patch("copilot.views.release_authorized_evidence", side_effect=release) as checked:
            for _ in range(2):
                messages = client.get(path).json()["messages"]
                self.assertEqual(len(messages), 100)
                self.assertEqual(sum(item["generation_outcome"] == "succeeded" for item in messages), 50)
            self.assertEqual(checked.call_count, 2)

    def test_immediate_post_suppresses_when_release_cannot_authorize(self):
        owner = User.objects.create_user("post@example.test", None, it_role=User.ITRole.IT_MEMBER)
        conversation = create_conversation(actor=owner)
        client = APIClient()
        client.force_login(owner)
        with (
            patch("copilot.conversations.retrieve_authorized_evidence", return_value=released()),
            patch("copilot.views.release_authorized_evidence",
                  side_effect=lambda *, actor, candidates, materialize: materialize(())),
        ):
            response = client.post(f"/api/v1/copilot/conversations/{conversation.pk}/messages",
                                   {"question": "reset"}, format="json")
        self.assertEqual(response.status_code, 201)
        answer = response.json()["assistant_message"]
        self.assertEqual((answer["generation_outcome"], answer["content"], answer["citations"]),
                         ("unavailable", "", []))
    def test_audit_rollback_and_complete_manifest_authorization(self):
        owner = User.objects.create_user("mock@example.test", None, it_role=User.ITRole.IT_MEMBER)
        conversation = create_conversation(actor=owner)
        kwargs = {"actor": owner, "conversation_id": conversation.pk, "question": "reset"}
        client = APIClient()
        client.force_login(owner)
        path = f"/api/v1/copilot/conversations/{conversation.pk}"
        with patch("copilot.conversations.retrieve_authorized_evidence", return_value=released()):
            with patch("copilot.conversations.record_critical_event", side_effect=DatabaseError):
                with self.assertRaises(DatabaseError):
                    submit_question(**kwargs)
            self.assertFalse(conversation.messages.exists())
            assistant = submit_question(**kwargs).assistant_message
        self.assertEqual(len(assistant.generation_evidence["sources"]), 2)
        self.assertEqual(len(assistant.citations), 1)

        def release(*, actor, candidates, materialize):
            return materialize([
                AuthorizedRetrievalCandidate(c.document_id, c.version_id, c.digest, "Source", 1)
                for c in candidates if str(c.document_id) not in withdrawn
            ])

        withdrawn = set()
        with patch("copilot.views.release_authorized_evidence", side_effect=release):
            payload = client.get(path).json()["messages"][-1]
            self.assertEqual(payload["generation_outcome"], "succeeded")
            self.assertNotIn("generation_evidence", payload)
            cited = assistant.citations[0]["document_id"]
            withdrawn.update(
                source["document_id"] for source in assistant.generation_evidence["sources"]
                if source["document_id"] != cited
            )
            payload = client.get(path).json()["messages"][-1]
            self.assertEqual((payload["generation_outcome"], payload["content"], payload["citations"]),
                             ("unavailable", "", []))
            withdrawn.clear()
            manifest = assistant.generation_evidence
            conversation.messages.filter(pk=assistant.pk).update(
                generation_evidence={**manifest, "sources": manifest["sources"][:1]},
            )
            self.assertEqual(client.get(path).json()["messages"][-1]["generation_outcome"], "unavailable")
