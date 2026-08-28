# A18 Event Types

Определённые на Step 0 типы событий:

- `COMM.RECEIVED` — получена новая коммуникация (сообщение, документ, сигнал).
- `DECISION.CREATED` — на основе COMM создано решение.
- `TASK.CREATED` — из решения выделена конкретная задача.
- `TASK.STARTED` — задача начала исполняться.
- `EVIDENCE.CREATED` — создан артефакт Evidence.
- `VERIFICATION.REQUESTED` — запрошена проверка Evidence.
- `VERIFICATION.PASSED` — проверка пройдена успешно.
- `VERIFICATION.FAILED` — проверка не пройдена.
- `TASK.COMPLETED` — задача закрыта (только после успешной верификации).
- `RISK.CLOSED` — связанный риск закрыт после успешного выполнения.

Каждое событие несёт обязательный envelope (см. event_envelope.schema.json).
Схемы для payload будут детализированы на Step 1.
