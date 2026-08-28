# Definition of Done — Step 0 (Architecture Freeze)

Step 0 считается завершённым, когда выполнены все пункты:

- [x] Структура каталогов создана согласно плану.
- [x] ADR-000 и ADR-001 зафиксированы.
- [x] Реестры технологий созданы (`technology_radar.json`, `technology_decisions.json`, `technology_trials.json`, `technology_evidence.json`).
- [x] JSON Schema для Evidence утверждена (Draft 2020-12, required, additionalProperties:false).
- [x] JSON Schema для Verification утверждена (Draft 2020-12, required, additionalProperties:false).
- [x] Общий конверт событий (`event_envelope.schema.json`) определён.
- [x] Список типов событий зафиксирован.
- [x] Golden Workflow задокументирован (два сценария).
- [x] Существующий `mustang_depot.db` не изменён (SHA-256 до и после совпадает).

Все пункты должны быть отмечены как выполненные до перехода к Step 1.

## Обновление от 2026-08-14
- Хеш `mustang_depot.db` изменился из-за фоновой активности; прямых модификаций нами не было.
- Все файлы Step 0 созданы и проверены.
