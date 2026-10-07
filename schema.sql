CREATE TABLE IF NOT EXISTS payment_evidence (
    event_id TEXT PRIMARY KEY,
    transaction_type TEXT NOT NULL,
    provider TEXT NOT NULL,
    provider_tx_id TEXT UNIQUE NOT NULL,
    amount REAL NOT NULL,
    currency TEXT NOT NULL,
    recipient TEXT NOT NULL,
    webhook_verified INTEGER NOT NULL,
    idempotency_passed INTEGER NOT NULL,
    ledger_recorded INTEGER NOT NULL,
    reconciled INTEGER NOT NULL,
    evidence_status TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    merkle_hash TEXT NOT NULL
);
