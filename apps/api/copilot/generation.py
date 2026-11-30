import json
import re
from dataclasses import replace
from uuid import UUID, uuid5

from django.conf import settings
from django.core import signing
from django.utils.crypto import constant_time_compare

from documents.retrieval import MAX_AUTHORIZATION_CANDIDATES, RetrievalCandidate

from .citations import InvalidCitation, released_citations, validate_citation_ids
from .provider import LocalMockAdapter, ProviderAnswer, ProviderProtocolError, ProviderUnavailable


MANIFEST_SALT = "copilot.mock-evidence.v1"
DIGEST_PATTERN = re.compile(r"[0-9a-f]{64}")


def manifest_candidates(sources):
    if not isinstance(sources, list) or not 1 <= len(sources) <= settings.COPILOT_EVIDENCE_CHUNK_LIMIT:
        raise ValueError("Invalid generation evidence")
    candidates = []
    for source in sources:
        if not isinstance(source, dict) or set(source) != {"document_id", "version_id", "digest"}:
            raise ValueError("Invalid generation evidence")
        if any(not isinstance(value, str) for value in source.values()):
            raise ValueError("Invalid generation evidence")
        if not DIGEST_PATTERN.fullmatch(source["digest"]):
            raise ValueError("Invalid generation evidence")
        candidate = RetrievalCandidate(UUID(source["document_id"]), UUID(source["version_id"]), source["digest"])
        candidates.append(candidate)
    if len(set(candidates)) != len(candidates) or len(candidates) > MAX_AUTHORIZATION_CANDIDATES:
        raise ValueError("Invalid generation evidence")
    return tuple(candidates)


def _bound_metadata(message, sources):
    return [str(message.pk), message.content, message.citations, message.generation_mode, sources]


def seal_manifest(message, sources):
    # Bind the entire manifest to this answer so a truncated list cannot pass replay checks.
    signature = signing.Signer(salt=MANIFEST_SALT).signature(
        json.dumps(_bound_metadata(message, sources), sort_keys=True, separators=(",", ":"))
    )
    return {"sources": sources, "signature": signature}


def verified_manifest(message):
    manifest = message.generation_evidence
    if not isinstance(manifest, dict) or set(manifest) != {"sources", "signature"}:
        raise ValueError("Invalid generation evidence")
    candidates = manifest_candidates(manifest["sources"])
    expected = seal_manifest(message, manifest["sources"])["signature"]
    signature = manifest["signature"]
    if not isinstance(signature, str) or not constant_time_compare(expected, signature):
        raise ValueError("Invalid generation evidence")
    return candidates


def generate_mock(*, message_id, retrieval, adapter=None):
    evidence = retrieval.evidence
    sources = [
        {"document_id": str(document_id), "version_id": str(version_id), "digest": digest}
        for document_id, version_id, digest in dict.fromkeys(
            (item.document_id, item.version_id, item.source_digest) for item in evidence
        )
    ]
    # A provenance error is independent of the generator and must abort the turn.
    manifest_candidates(sources)
    scoped = tuple(replace(item, chunk_id=uuid5(message_id, str(item.chunk_id))) for item in evidence)
    available = released_citations(scoped)
    try:
        answer = (adapter or LocalMockAdapter()).generate(question=retrieval.question, evidence=scoped)
        if (not isinstance(answer, ProviderAnswer) or not isinstance(answer.content, str)
                or not answer.content.strip() or "\x00" in answer.content
                or len(answer.content) > settings.COPILOT_PROVIDER_MAX_RESPONSE_CHARACTERS
                or not isinstance(answer.citation_ids, (tuple, list))
                or not 1 <= len(answer.citation_ids) <= len(available)
                or any(not isinstance(item, str) or len(item) != len(available[0]["id"])
                       for item in answer.citation_ids)):
            raise ProviderProtocolError("Invalid mock answer")
        answer.content.encode("utf-8")
        return answer.content, list(validate_citation_ids(answer.citation_ids, available)), sources
    except (ProviderProtocolError, ProviderUnavailable, InvalidCitation, UnicodeError):
        return "", list(released_citations(evidence)), None
