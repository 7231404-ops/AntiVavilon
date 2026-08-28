# A18 Foundation v0.1+

Система контрактного ядра A18: Evidence Gate, Verification Engine, Golden Workflow.

## Структура
- `core/contracts/` — модели и валидация Evidence, Verification.
- `core/events/` — события с корреляцией.
- `core/evidence/` — Evidence Gate.
- `core/verification/` — Verification Engine (8 политик).
- `core/workflows/` — Golden Workflow.
- `core/storage/` — SQLite-хранилище (a18_foundation.db).
- `core/interfaces/` — CLI, HTTP API, Telegram-мост/Poller.
- `core/observability/` — JSON-логирование и чтение логов.

## Запуск
### Тесты
### CLI
### HTTP API
### HTTP APIЭндпоинты: `/`, `/health`, `/run`, `/events`, `/events/csv`, `/logs`.

### Telegram Poller
## Важно
- Не изменяйте `data/mustang_depot.db` — это production-база.
- Foundation использует отдельную `data/a18_foundation.db`.

## Статус
Все целевые тесты проходят (36+).
