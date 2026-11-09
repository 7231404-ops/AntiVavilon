# Gate 3 RESOLUTION — 2026-11-09

## Scope
Evidence for payment confirmations in commercial_artifacts (antivavilon.db)
+ backfill of 19 pre-Gate3 PAID records into evidence_log (knowledge_base.db).

## Changes
1. `verify_then_regenerate.py:log_fact_to_evidence()`
   - added `payload_dict: dict = None` parameter
   - added `-> bool` return (True = new, False = duplicate/error)
   - canonical JSON: `separators=(",", ":")` matching insert_evidence.py

2. `scripts/kaspi_gate.py:seal_and_certify()`
   - after `UPDATE commercial_artifacts SET status='PAID'`
   - writes `PAY-ART-{seal}` to evidence_log with full payload
   - failure does NOT block payment (evidence is audit, not gate)
   - import: `from verify_then_regenerate import log_fact_to_evidence`

3. `scripts/evidence_reconcile.py` (NEW)
   - dry-run by default, `--apply` for actual backfill
   - timestamp from commercial_artifacts.created_at (not time.time())
   - payload marks `"backfill": true, "original_created_at": ...`
   - GATE3_BACKFILL_START / GATE3_ACTIVE boundary markers

## Evidence
- Faux e2e test (test_gate3_e2e_faux.py): PASS
  - isolated copies in $TMPDIR
  - artifact id=1 -> PAID, evidence seq=11, chain exit=0
  - prod sha256 unchanged before/after
- A-hard v2 regression (10x20, 0 delay): PASS
- Payload refactor test (test_gate3_payload.py): PASS
  - canonical format, idempotency, chain, prod isolation
- Rollback test: UPDATE/DELETE on evidence_log -> `append-only` trigger
- Backfill apply: ok=19 dup=0 err=0
  - 7 -> 28 records (7 original + 1 start marker + 19 PAY-ART + 1 active marker)
  - seq 1..31, all chain OK, exit=0
  - idempotency: 2nd dry-run missing=0

## Baseline
- Before backfill: sha256=870046a8b41dc7be5b1fff7fcd052f8940a224fd411b415a9adb43fb3a6627ef
- After backfill:  sha256=0b612538b1477f93550ac39c6647d9fbd21b829023adecb42b7b646ee9c9ebf9
- checksums: evidence_gate_checksums_gate3_pass.txt

## Remaining (Gate 4 scope, NOT in this gate)
9 write points still without VTR:
- commercial/gateway/order_manager.py:34
- remote_bot.py:450, 481 (commercial_artifacts), 227 (orders)
- confirm_pay.py:46
- a18_kaspi_listener.py:72
- a18_payment_gate.py:106
- a18_client_delivery.py:76
- a18_bot.py:203
- tron_watcher.py:101
- a18_docflow.db.invoices: NO evidence integration yet (PAY-INV-* prefix reserved)

These are OUT OF SCOPE for Gate 3.
