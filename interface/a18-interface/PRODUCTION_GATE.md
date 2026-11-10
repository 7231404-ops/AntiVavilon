# A18.Interface — Production Gate

The production gate verifies the **real `mustang_depot.db` without modifying it**.
It opens the source SQLite database read-only, takes an online SQLite backup snapshot, and verifies the snapshot. It hashes the source before and after and fails if the source changed during the gate.

## Termux

```bash
cd ~/AntiVavilon/a18-interface
python3 production_gate.py --db ~/AntiVavilon/data/mustang_depot.db
```

Recommended: stop Interface writers for the few seconds of the gate so the final `source_db_unchanged=TRUE` is deterministic.

## Checks

- SQLite `integrity_check`
- `foreign_key_check`
- required Interface tables
- valid action states
- terminal `action -> evidence -> verification` linkage
- successful execution hashes
- unique `request_id`
- `action -> policy decision` linkage
- no dangling evidence
- source DB SHA-256 unchanged during the gate

A PASS means the database passed these structural and evidence invariants at the observed point in time. It does not certify Android external commands or business correctness.
