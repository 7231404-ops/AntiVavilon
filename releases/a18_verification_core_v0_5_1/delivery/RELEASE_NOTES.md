# A18 Verification Core v0.5.1

## Status

FROZEN RELEASE CANDIDATE — RELEASE GATE PASS (7/7)

## Purpose

A18 Verification Core provides deterministic verification of:

Decision -> Task -> Evidence -> Verification

with a persistent SQLite audit trail.

## v0.5 defect

v0.5 generated `event_hash` exclusively from the verification
payload.

Therefore, two identical verification attempts produced the same
hash and violated the UNIQUE constraint on `event_hash`.

Result:

`sqlite3.IntegrityError: UNIQUE constraint failed: audit_events.event_hash`

v0.5 was therefore explicitly NOT frozen.

## v0.5.1 repair

A unique `event_id` is generated for every audit event.

The event identity is now incorporated into `event_hash`.

This permits repeated identical verification attempts to remain
separate audit events while preserving cryptographic integrity.

## Verification

Release Gate:

7/7 PASS

Unit tests:

11/11 PASS

Additional gates:

- Unique Event Identity: PASS
- History / Query Gates: PASS
- Reopen Persistence: PASS
- Event Hash Integrity: PASS
- Runtime Safety Gate: PASS
- Final Multi-Event Integrity: PASS

## Safety behavior

No evidence:

UNVERIFIED / closed=False

Non-independent evidence:

REQUIRE_HUMAN_REVIEW / closed=False

Independent evidence:

VERIFIED / closed=True

## Freeze principle

The v0.5.1 implementation is frozen only after:

1. Release Gate PASS
2. Source checksums generated
3. Client archive created
4. Archive checksum verified
5. Delivery archive verified
6. Source and delivery archive hashes compared
7. Archive integrity verified
