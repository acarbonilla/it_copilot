from collections.abc import Mapping
from math import ceil

from django.core.exceptions import PermissionDenied
from django.db import transaction

from documents.artifact_coordination import lock_artifact_publication
from documents.retrieval import MAX_AUTHORIZATION_CANDIDATES, RetrievalCandidate, release_authorized_evidence
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework.response import Response
from rest_framework.views import APIView

from .conversations import (
    ConversationLimitReached, ConversationUnavailable, create_conversation,
    delete_conversation, owned_conversation, owned_conversations, submit_question,
)
from .retrieval import InvalidQuestion
from .generation import verified_manifest


def _error(code, message, status):
    return Response({"error": {"code": code, "message": message}}, status=status)


def _private_response(payload, status=200):
    return Response(payload, status=status, headers={"Cache-Control": "private, no-store"})


def _conversation_payload(conversation):
    return {
        "id": str(conversation.pk), "title": conversation.title,
        "created_at": conversation.created_at, "updated_at": conversation.updated_at,
        "last_activity_at": conversation.last_activity_at,
        "retention_expires_at": conversation.retention_expires_at,
    }


def _message_payload(message, outcome):
    suppress = outcome == "unavailable"
    return {
        "id": str(message.pk), "role": message.role.lower(),
        "content": "" if suppress else message.content,
        "generation_mode": "mock" if message.generation_mode == "MOCK" else "disabled",
        "generation_outcome": outcome,
        "grounding_status": message.grounding_status.lower(),
        "provider_status": message.provider_status.lower(),
        "citations": [] if suppress else message.citations,
        "created_at": message.created_at,
    }


def _generation_state(message):
    if (message.generation_mode == "DISABLED" and message.generation_evidence is None
            and (message.role == "USER" or not message.content)):
        return "not_attempted", ()
    if (message.generation_mode == "MOCK" and message.role == "ASSISTANT"
            and message.grounding_status == "REFERENCES" and message.provider_status == "DISABLED"):
        if message.content == "" and message.generation_evidence is None:
            return "fallback", ()
        if message.content and message.citations:
            try:
                return "succeeded", verified_manifest(message)
            except (TypeError, ValueError):
                pass
    return "unavailable", ()


def _authorized_messages(actor, messages):
    prepared = [(message, *_generation_state(message)) for message in messages]
    pending = sorted(
        {candidate for _, _, candidates in prepared for candidate in candidates},
        key=lambda candidate: (candidate.document_id, candidate.version_id, candidate.digest),
    )
    allowed = set()

    def render():
        return [
            _message_payload(message, outcome if allowed.issuperset(candidates) else "unavailable")
            for message, outcome, candidates in prepared
        ]

    # The outer transaction retains each batch's locks through final materialization.
    for start in range(0, len(pending), MAX_AUTHORIZATION_CANDIDATES):
        batch = pending[start:start + MAX_AUTHORIZATION_CANDIDATES]
        final = start + len(batch) == len(pending)

        def materialize(items):
            allowed.update(RetrievalCandidate(item.document_id, item.version_id, item.digest) for item in items)
            return render() if final else None

        payload = release_authorized_evidence(actor=actor, candidates=batch, materialize=materialize)
        if final:
            return payload
    return render()


def _failure(exc):
    if isinstance(exc, PermissionDenied):
        return _error("authentication_required", "Authentication required", 401)
    if isinstance(exc, ConversationUnavailable):
        return _error("not_found", "Conversation not found", 404)
    if isinstance(exc, (InvalidQuestion, ValueError, TypeError)):
        return _error("invalid_request", "Request is invalid", 400)
    if isinstance(exc, ConversationLimitReached):
        return _error("conversation_limit", "Conversation message limit reached", 409)
    return _error("request_failed", "Request could not be completed", 503)


@method_decorator(csrf_protect, name="dispatch")
class ConversationCollectionView(APIView):
    permission_classes = []

    def get(self, request):
        try:
            page = int(request.query_params.get("page", 1))
            page_size = int(request.query_params.get("page_size", 25))
            if page < 1 or not 1 <= page_size <= 100:
                raise ValueError
            queryset = owned_conversations(actor=request.user)
            count = queryset.count(); start = (page - 1) * page_size
            return Response({
                "conversations": [_conversation_payload(item) for item in queryset[start:start + page_size]],
                "pagination": {"page": page, "page_size": page_size, "count": count,
                               "total_pages": ceil(count / page_size) if count else 0},
            })
        except Exception as exc:
            return _failure(exc)

    def post(self, request):
        try:
            if not isinstance(request.data, Mapping) or set(request.data) - {"title"}:
                raise ValueError
            conversation = create_conversation(actor=request.user, title=request.data.get("title", "New conversation"))
            return Response({"conversation": _conversation_payload(conversation)}, status=201)
        except Exception as exc:
            return _failure(exc)


@method_decorator(csrf_protect, name="dispatch")
class ConversationDetailView(APIView):
    permission_classes = []

    def get(self, request, conversation_id):
        try:
            with transaction.atomic():
                lock_artifact_publication()
                conversation = owned_conversation(actor=request.user, conversation_id=conversation_id, lock=True)
                messages = conversation.messages.all()[:100]
                return _private_response({"conversation": _conversation_payload(conversation),
                                          "messages": _authorized_messages(request.user, messages)})
        except Exception as exc:
            return _failure(exc)

    def delete(self, request, conversation_id):
        try:
            delete_conversation(actor=request.user, conversation_id=conversation_id)
            return Response(status=204)
        except Exception as exc:
            return _failure(exc)


@method_decorator(csrf_protect, name="dispatch")
class ConversationMessageView(APIView):
    permission_classes = []

    def post(self, request, conversation_id):
        try:
            if not isinstance(request.data, Mapping) or set(request.data) != {"question"}:
                raise ValueError
            with transaction.atomic():
                result = submit_question(
                    actor=request.user, conversation_id=conversation_id, question=request.data["question"],
                )
                user, assistant = _authorized_messages(request.user, (result.user_message, result.assistant_message))
                return _private_response({
                    "conversation": _conversation_payload(result.conversation),
                    "user_message": user,
                    "assistant_message": assistant,
                }, status=201)
        except Exception as exc:
            return _failure(exc)
