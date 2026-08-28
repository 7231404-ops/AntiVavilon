# A18 Golden Workflow

Два обязательных сценария для проверки целостности Evidence Gate.

## Сценарий 1: Успешное выполнение
COMM.RECEIVED
  ↓
DECISION.CREATED
  ↓
TASK.CREATED
  ↓
TASK.STARTED
  ↓
EVIDENCE.CREATED
  ↓
VERIFICATION.REQUESTED
  ↓
VERIFICATION.PASSED
  ↓
TASK.COMPLETED

## Сценарий 2: Провал верификации
EVIDENCE.CREATED
  ↓
VERIFICATION.REQUESTED
  ↓
VERIFICATION.FAILED
  ↓
TASK остаётся OPEN (не закрывается)

Этот сценарий доказывает, что Evidence Gate не позволяет закрыть задачу без достаточного доказательства.

## Требования к реализации
- Каждое событие несёт корреляционный и причинный идентификаторы.
- Повторное выполнение шага не должно создавать дубликаты событий (идемпотентность).
- Цепочку COMM → TASK можно восстановить по correlation_id.
