import threading
from datetime import timedelta
from unittest import skipUnless
from unittest.mock import patch

from django.db import connection, connections, transaction
from django.test import TransactionTestCase
from django.utils import timezone

from accounts.models import User
from copilot.conversations import ConversationUnavailable, _delete_expired_ids, _expiry, create_conversation, submit_question
from copilot.models import CopilotConversation, CopilotMessage
from copilot.retrieval import RetrievalResult
from documents.artifact_coordination import lock_artifact_publication
from documents.models import ArtifactPublicationGuard


@skipUnless(connection.vendor == "mysql", "Native MySQL contract")
class NativeMySQLConversationTests(TransactionTestCase):
    def setUp(self):
        ArtifactPublicationGuard.objects.get_or_create(pk=1, defaults={"singleton": True})

    def test_submission_cannot_renew_after_expiring_while_waiting_for_guard(self):
        owner = User.objects.create_user("queued-retention@example.test", None, it_role=User.ITRole.IT_MEMBER)
        before = timezone.now()
        deadline = before + timedelta(seconds=1)
        expired = create_conversation(actor=owner, now=before)
        eligible = create_conversation(actor=owner, now=before)
        CopilotConversation.objects.filter(pk=expired.pk).update(retention_expires_at=deadline)
        waiting = threading.Event()
        clock = before
        errors = []

        def acquire_guard():
            waiting.set()
            return lock_artifact_publication()

        def submit():
            try:
                submit_question(actor=owner, conversation_id=expired.pk, question="queued")
            except Exception as exc:
                errors.append(exc)
            finally:
                connections.close_all()

        thread = threading.Thread(target=submit)
        with (
            patch("copilot.conversations.timezone.now", side_effect=lambda: clock),
            patch("copilot.conversations.lock_artifact_publication", side_effect=acquire_guard),
            patch("copilot.conversations.retrieve_authorized_evidence",
                  return_value=RetrievalResult("eligible", (), True)) as retrieve,
        ):
            with transaction.atomic():
                lock_artifact_publication()
                thread.start()
                arrived = waiting.wait(10)
                clock = deadline
            thread.join(15)
            self.assertTrue(arrived)
            self.assertFalse(thread.is_alive())
            self.assertEqual(len(errors), 1, errors)
            self.assertIsInstance(errors[0], ConversationUnavailable)
            retrieve.assert_not_called()
            expired.refresh_from_db()
            self.assertEqual(expired.retention_expires_at, deadline)
            self.assertEqual(expired.last_activity_at, before)
            self.assertFalse(expired.messages.exists())

            submit_question(actor=owner, conversation_id=eligible.pk, question="eligible")
            eligible.refresh_from_db()
            self.assertEqual(eligible.last_activity_at, deadline)
            self.assertEqual(eligible.retention_expires_at, _expiry(deadline))
            self.assertEqual(eligible.messages.count(), 2)

    def test_concurrent_turns_serialize_without_partial_pairs(self):
        owner = User.objects.create_user("native-turns@example.test", None, it_role=User.ITRole.IT_MEMBER)
        conversation = create_conversation(actor=owner)
        barrier = threading.Barrier(2); errors = []

        def submit(question):
            try:
                connections.close_all(); actor = User.objects.get(pk=owner.pk); barrier.wait()
                with patch("copilot.conversations.retrieve_authorized_evidence",
                           return_value=RetrievalResult(question, (), True)):
                    submit_question(actor=actor, conversation_id=conversation.pk, question=question)
            except Exception as exc:
                errors.append(exc)
            finally:
                connections.close_all()

        threads = [threading.Thread(target=submit, args=(f"question {index}",)) for index in range(2)]
        for thread in threads: thread.start()
        for thread in threads: thread.join(15)
        self.assertEqual(errors, [])
        self.assertEqual(CopilotMessage.objects.filter(conversation=conversation).count(), 4)

    def test_renewal_after_stale_cleanup_selection_prevents_deletion(self):
        owner = User.objects.create_user("native-retention@example.test", None, it_role=User.ITRole.IT_MEMBER)
        selected_at = timezone.now()
        conversation = create_conversation(actor=owner, now=selected_at - timedelta(days=31))
        stale_candidates = tuple(CopilotConversation.objects.filter(
            retention_expires_at__lte=selected_at,
        ).values_list("id", flat=True))
        selected = threading.Event(); renewed = threading.Event(); errors = []; deleted = []

        def cleanup():
            try:
                connections.close_all(); selected.set()
                if not renewed.wait(10):
                    raise RuntimeError("renewal synchronization timed out")
                deleted.extend(_delete_expired_ids(candidate_ids=stale_candidates, now=selected_at))
            except Exception as exc:
                errors.append(exc)
            finally:
                connections.close_all()

        def renew():
            try:
                connections.close_all()
                if not selected.wait(10):
                    raise RuntimeError("selection synchronization timed out")
                CopilotConversation.objects.filter(pk=conversation.pk).update(
                    last_activity_at=selected_at,
                    retention_expires_at=selected_at + timedelta(days=30),
                )
            except Exception as exc:
                errors.append(exc)
            finally:
                renewed.set(); connections.close_all()

        threads = [threading.Thread(target=cleanup), threading.Thread(target=renew)]
        for thread in threads: thread.start()
        for thread in threads: thread.join(15)
        self.assertEqual(errors, [])
        self.assertEqual(deleted, [])
        self.assertTrue(CopilotConversation.objects.filter(pk=conversation.pk).exists())
