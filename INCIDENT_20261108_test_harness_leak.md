# INCIDENT 2026-11-08: Test harness leaked into prod DB

## Severity: HIGH (data integrity, no business data lost)
## Status: RESOLVED (restored from gate1, seq=10 re-logged)

## Root cause
Termux + Python 3.13 multiprocessing spawn reimports target module in children.
Module-level DB = Path.home()/.../knowledge_base.db always resolves to prod.
`fix.DB = test_db` in parent NOT visible in spawned children.

## Impact
- a18_docflow.db: untouched (checksum ef92c5fd... unchanged)
- evidence_log: polluted to 457 records, restored to 7
- No real client data lost (polluted entries were test-generated A18-CONC-*, A18-HARD-*, A18-FIX-*)

## Recovery
1. Preserved polluted DB: data/knowledge_base.db.polluted_by_test.20261108_145948 (acc465ea...)
2. Restored from data/knowledge_base.db.gate1.20261108_134031 (6 records, chain OK)
3. Re-logged A18-INV-261108-5559 → seq=10
4. Final state: 7 records, chain OK, checksum 870046a8...
5. Exact byte match to 56b9ecd9... impossible (timestamp in payload)

## Prevention (mandatory before next concurrency test)
1. Pass db_path as ARGUMENT to worker, never via module global
2. Assert prod DB count == expected BEFORE copy
3. Assert copy checksum == baseline BEFORE test
4. Peer review of test harness by auditor

## Resolution (Gate 2 close)
- log_fact_to_evidence replaced with TOCTOU-safe (BEGIN IMMEDIATE + MAX(seq)+1 + retry).
- A-hard v2 (corrected harness, 10x20, 0 delay) PASS on both gate2fix and main.
- VTR self-test PASS (no prod writes, prod unchanged 7/10 before+after).
- Test B (SQL migration) PASS: no old doc_number in queries targeting invoices.
- Test C (restore from gate1) PASS: 6 records, chain OK, exit=0.
- Prod remains 7 records, max_seq=10, chain OK.
- New baseline: evidence_gate_checksums_gate2_pass.txt
