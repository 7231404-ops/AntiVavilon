# A18 RADIO v1.2 — Promotion Port Mismatch

Date: 2026-08-22

The frozen DEV source was promoted to production without changing
the development bind port.

Observed:

- production filename: a18_server_8888.py
- production expected port: 8888
- promoted source bind: 0.0.0.0:8889
- HTTP 8888: unavailable
- HTTP 8889: operational
- process: alive
- Python syntax: valid

Root cause:

DEV port 8889 remained in the promoted source.

Impact:

Production v1.2 promotion was NOT considered complete.

Resolution:

Perform controlled port-only correction from 8889 to 8888,
then generate a new SHA and rerun the full production runtime gate.

Rollback:

A18_RADIO_v1.1_BACKUP_20260822 remains available.
