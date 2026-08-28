"""A18 Verification Engine: проверка Evidence по политикам."""

from typing import Callable, Optional, Iterable
from datetime import datetime, timezone
from core.contracts.models import Verification
from core.contracts.validators import validate_sha256, validate_evidence


def policy_checksum_match(evidence: dict, expected_sha256: Optional[str] = None) -> tuple[bool, str]:
    """Проверяет, что хеш Evidence совпадает с ожидаемым."""
    actual = evidence.get('sha256', '')
    if not validate_sha256(actual):
        return False, "Invalid sha256 format"
    if expected_sha256 and actual.lower() != expected_sha256.lower():
        return False, "Checksum mismatch"
    return True, "Checksum valid"


def policy_timestamp_valid(evidence: dict) -> tuple[bool, str]:
    """Проверяет, что created_at не в будущем и имеет валидный ISO-8601."""
    created_at = evidence.get('created_at', '')
    try:
        dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
    except ValueError:
        return False, "Invalid timestamp format"
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    if dt > now:
        return False, "Timestamp is in the future"
    return True, "Timestamp valid"


def policy_source_allowlist(evidence: dict, allowed_sources: Optional[Iterable[str]] = None) -> tuple[bool, str]:
    """Проверяет, что source Evidence находится в разрешённом списке."""
    if allowed_sources is None:
        return False, "allowed_sources not provided"
    allowed = set(allowed_sources)
    source = evidence.get('source', '')
    if source not in allowed:
        return False, f"Source '{source}' not in allowlist"
    return True, "Source allowed"


def policy_type_allowlist(evidence: dict, allowed_types: Optional[Iterable[str]] = None) -> tuple[bool, str]:
    """Проверяет, что type Evidence находится в разрешённом списке."""
    if allowed_types is None:
        return False, "allowed_types not provided"
    allowed = set(allowed_types)
    etype = evidence.get('type', '')
    if etype not in allowed:
        return False, f"Type '{etype}' not in allowlist"
    return True, "Type allowed"


def policy_object_uri_prefix(evidence: dict, allowed_prefixes: Optional[Iterable[str]] = None) -> tuple[bool, str]:
    """Проверяет, что object_uri начинается с одного из разрешённых префиксов."""
    if allowed_prefixes is None:
        return False, "allowed_prefixes not provided"
    prefixes = list(allowed_prefixes)
    uri = evidence.get('object_uri', '')
    for prefix in prefixes:
        if uri.startswith(prefix):
            return True, "Object URI prefix allowed"
    return False, f"Object URI '{uri}' not allowed"


def policy_file_size_limit(evidence: dict, max_bytes: int) -> tuple[bool, str]:
    """Проверяет, что размер объекта (size_bytes) не превышает max_bytes."""
    size = evidence.get('size_bytes')
    if size is None:
        return False, "size_bytes not provided in evidence"
    try:
        size_int = int(size)
    except (TypeError, ValueError):
        return False, "size_bytes must be integer"
    if size_int > max_bytes:
        return False, f"File size {size_int} exceeds limit {max_bytes}"
    return True, "File size allowed"


def policy_mime_type(evidence: dict, allowed_mime_types: Optional[Iterable[str]] = None) -> tuple[bool, str]:
    """Проверяет, что MIME-тип evidence находится в разрешённом списке."""
    if allowed_mime_types is None:
        return False, "allowed_mime_types not provided"
    allowed = set(allowed_mime_types)
    mime = evidence.get('mime_type', '')
    if mime not in allowed:
        return False, f"MIME type '{mime}' not in allowlist"
    return True, "MIME type allowed"


def policy_schema_valid(evidence: dict) -> tuple[bool, str]:
    """Проверяет Evidence по базовой схеме (обязательные поля и форматы)."""
    errors = validate_evidence(evidence)
    if errors:
        return False, f"Schema invalid: {errors[0]}"
    return True, "Schema valid"


# Реестр доступных политик
POLICIES: dict[str, Callable[..., tuple[bool, str]]] = {
    'checksum_match': policy_checksum_match,
    'timestamp_valid': policy_timestamp_valid,
    'source_allowlist': policy_source_allowlist,
    'type_allowlist': policy_type_allowlist,
    'object_uri_prefix': policy_object_uri_prefix,
    'file_size_limit': policy_file_size_limit,
    'mime_type': policy_mime_type,
    'schema_valid': policy_schema_valid,
}


class VerificationEngine:
    """Выполняет проверку Evidence по указанной политике и создаёт Verification."""

    @staticmethod
    def verify(
        evidence: dict,
        policy: str,
        verifier: str = "A18_VERIFICATION_ENGINE",
        policy_kwargs: Optional[dict] = None,
    ) -> Verification:
        """
        Проверяет Evidence по политике и возвращает объект Verification.

        :param evidence: словарь Evidence, прошедший EvidenceGate
        :param policy: имя политики (ключ в POLICIES)
        :param verifier: кто проверяет
        :param policy_kwargs: дополнительные параметры политики
        :return: Verification с result PASS/FAIL
        """
        if policy not in POLICIES:
            raise ValueError(f"Unknown policy: {policy}")

        policy_fn = POLICIES[policy]
        kwargs = policy_kwargs or {}
        passed, reason = policy_fn(evidence, **kwargs)
        result = "PASS" if passed else "FAIL"

        return Verification.new(
            evidence_id=evidence['evidence_id'],
            policy=policy,
            result=result,
            reason=reason,
            verifier=verifier,
        )
