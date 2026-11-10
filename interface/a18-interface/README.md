# A18.Interface 0.2.1 — Independent Verification

Локальный, аудируемый Human-in-the-Loop мост между интерфейсом и A18 на Android/Termux.

## Hardening 0.2.0

- HTTP API теперь требует локальную `HttpOnly; SameSite=Strict` session-cookie после открытия `/`.
- `/api/health` и `/api/actions` больше не являются публичными read-only endpoints.
- Секрет больше не встраивается в HTML/JavaScript.
- Подтверждение действия переведено на атомарный `pending -> approved` (`UPDATE ... WHERE status='pending'`).
- Переходы состояний остаются строго монотонными и атомарными.
- Для выполненных действий сохраняются `exit_code`, SHA-256 stdout/stderr и переходы с `previous_status`.
- Ошибки HTTP верхнего уровня фиксируются в audit log без выдачи внутренних деталей клиенту.
- Миграция добавляет новые поля без разрушения существующей `mustang_depot.db`.

## Граница безопасности

Сервис слушает только `127.0.0.1`, `::1` или `localhost`. Allowlist действий не расширен:
clipboard, TTS, http/https URL, `a18 status`, `a18 health`, `a18 sam audit`.
Платежи, удаление, отправка сообщений, публикация и глобальные Android-нажатия запрещены.

## Проверка

```bash
python3 -m py_compile a18_interface.py
PYTHONPATH=. python3 -m unittest discover -s tests -v
sha256sum -c SHA256SUMS
```

Следующий логичный этап — 0.2 с отдельной policy/evidence моделью, не расширение Android-действий.

## Evidence / Policy Gate 0.2.0

- Каждое предложение получает `request_id`.
- Каждая политика фиксируется в `interface_policy_decisions`.
- Исполнение создаёт неизменяемую запись `interface_evidence` с verdict и SHA-256 stdout.
- Успешное исполнение получает `VERIFIED`; ошибка исполнения — `REJECTED`.
- Действие связывает `request_id -> evidence_id -> verification`.
- Добавлен `GET /api/evidence?action_id=N` для аудита доказательства.
- Allowlist и граница localhost не расширены.

## Independent Release Gate 0.2.1

`release_gate.py` is an external verifier and intentionally does not import the application module. It checks:

- required release files and absence of `__pycache__` / `.pyc`;
- SHA-256 manifest;
- localhost-only bind, session-cookie hardening and token non-embedding;
- monotonic/atomic approval invariant;
- allowlist boundary and forbidden-action names;
- Python compilation and the packaged unit tests;
- optional production DB integrity, terminal evidence linkage and absence of dangling evidence;
- optional ZIP CRC/inventory integrity.

Run from the package directory:

```bash
python3 release_gate.py
python3 release_gate.py --db ~/AntiVavilon/data/mustang_depot.db
python3 release_gate.py --zip ../A18_INTERFACE_0.2.1-INDEPENDENT-VERIFY.zip
```

A `PASS` means the verifier found no release-gate violation; it is not a claim that Android/Termux external dependencies are installed.
