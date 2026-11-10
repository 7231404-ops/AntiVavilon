-- Журнал доказательств: append-only, с хэш-цепочкой
CREATE TABLE IF NOT EXISTS evidence_log (
    seq           INTEGER PRIMARY KEY AUTOINCREMENT,
    act_id        TEXT NOT NULL UNIQUE,
    incident_id   INTEGER REFERENCES ktz_incidents(id),
    node_id       TEXT NOT NULL,
    payload       TEXT NOT NULL,
    prev_hash     TEXT NOT NULL,
    payload_hash  TEXT NOT NULL,
    entry_hash    TEXT NOT NULL,
    signature     TEXT,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TRIGGER IF NOT EXISTS evidence_no_update
BEFORE UPDATE ON evidence_log
BEGIN
    SELECT RAISE(ABORT, 'evidence_log is append-only');
END;

CREATE TRIGGER IF NOT EXISTS evidence_no_delete
BEFORE DELETE ON evidence_log
BEGIN
    SELECT RAISE(ABORT, 'evidence_log is append-only');
END;
