"""A18 Contracts: валидация моделей без внешних зависимостей."""

import re
from datetime import datetime
from uuid import UUID


UUID_RE = re.compile(
    r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$'
)
SHA256_RE = re.compile(r'^[a-fA-F0-9]{64}$')


def validate_uuid(value: str) -> bool:
    """Проверяет, что строка является UUID v4."""
    if not isinstance(value, str) or not UUID_RE.match(value):
        return False
    try:
        UUID(value)
        return True
    except ValueError:
        return False


def validate_sha256(value: str) -> bool:
    """Проверяет строку на соответствие SHA-256 хешу."""
    return isinstance(value, str) and bool(SHA256_RE.match(value))


def validate_iso8601(value: str) -> bool:
    """Проверяет, что строка является валидной ISO-8601 датой."""
    if not isinstance(value, str):
        return False
    try:
        # принимаем как с timezone, так и без
        datetime.fromisoformat(value.replace('Z', '+00:00'))
        return True
    except ValueError:
        return False


def validate_evidence(data: dict) -> list[str]:
    """Валидирует словарь Evidence. Возвращает список ошибок (пустой, если всё ок)."""
    errors = []

    required = [
        'evidence_id', 'source', 'type', 'created_at', 'sha256',
        'object_uri', 'workflow_id', 'decision_id', 'task_id',
        'agent_id', 'status'
    ]

    for field in required:
        if field not in data:
            errors.append(f'Missing required field: {field}')

    if 'evidence_id' in data and not validate_uuid(data['evidence_id']):
        errors.append('evidence_id must be UUID v4')
    if 'sha256' in data and not validate_sha256(data['sha256']):
        errors.append('sha256 must be 64 hex chars')
    if 'created_at' in data and not validate_iso8601(data['created_at']):
        errors.append('created_at must be ISO-8601 datetime')
    if 'status' in data and data['status'] not in ('CREATED', 'REJECTED'):
        errors.append('status must be CREATED or REJECTED')
    for f in ['source', 'type', 'object_uri', 'workflow_id', 'decision_id', 'task_id', 'agent_id']:
        if f in data and (not isinstance(data[f], str) or len(data[f].strip()) == 0):
            errors.append(f'{f} must be a non-empty string')

    return errors


def validate_verification(data: dict) -> list[str]:
    """Валидирует словарь Verification. Возвращает список ошибок."""
    errors = []

    required = [
        'verification_id', 'evidence_id', 'policy', 'checked_at',
        'verifier', 'result', 'reason'
    ]

    for field in required:
        if field not in data:
            errors.append(f'Missing required field: {field}')

    if 'verification_id' in data and not validate_uuid(data['verification_id']):
        errors.append('verification_id must be UUID v4')
    if 'evidence_id' in data and not validate_uuid(data['evidence_id']):
        errors.append('evidence_id must be UUID v4')
    if 'checked_at' in data and not validate_iso8601(data['checked_at']):
        errors.append('checked_at must be ISO-8601 datetime')
    if 'result' in data and data['result'] not in ('PASS', 'FAIL'):
        errors.append('result must be PASS or FAIL')
    for f in ['policy', 'verifier', 'reason']:
        if f in data and (not isinstance(data[f], str) or len(data[f].strip()) == 0):
            errors.append(f'{f} must be a non-empty string')

    return errors
