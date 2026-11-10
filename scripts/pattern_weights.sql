-- п.2 whitepaper: адаптивная калибровка порогов по финансовому сигналу
-- (Success Fee оплачен → порог ниже, Dispute → порог выше)

CREATE TABLE IF NOT EXISTS pattern_weights (
    pattern_id          TEXT PRIMARY KEY,
    node_id             TEXT NOT NULL,
    description         TEXT,
    baseline_norm       REAL NOT NULL,       -- исходная норма (эталон)
    current_threshold   REAL NOT NULL,       -- текущий рабочий порог
    success_count       INTEGER NOT NULL DEFAULT 0,
    dispute_count       INTEGER NOT NULL DEFAULT 0,
    last_signal_at      DATETIME,
    last_updated        DATETIME DEFAULT CURRENT_TIMESTAMP,
    CHECK (baseline_norm > 0),
    CHECK (current_threshold > 0),
    CHECK (success_count >= 0),
    CHECK (dispute_count >= 0)
);

CREATE TABLE IF NOT EXISTS pattern_signals (
    signal_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    act_id              TEXT NOT NULL REFERENCES evidence_log(act_id),
    pattern_id          TEXT NOT NULL REFERENCES pattern_weights(pattern_id),
    outcome             TEXT NOT NULL CHECK (outcome IN ('paid','disputed')),
    amount_kzt          REAL,
    notes               TEXT,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Журнал сигналов тоже append-only: иначе можно «накрутить» порог
CREATE TRIGGER IF NOT EXISTS pattern_signals_no_update
BEFORE UPDATE ON pattern_signals
BEGIN
    SELECT RAISE(ABORT, 'pattern_signals is append-only');
END;

CREATE TRIGGER IF NOT EXISTS pattern_signals_no_delete
BEFORE DELETE ON pattern_signals
BEGIN
    SELECT RAISE(ABORT, 'pattern_signals is append-only');
END;

-- Адаптация: при вставке сигнала сдвигаем счётчики и порог
CREATE TRIGGER IF NOT EXISTS pattern_signal_adapt
AFTER INSERT ON pattern_signals
BEGIN
    UPDATE pattern_weights
    SET success_count = success_count + (CASE WHEN new.outcome='paid' THEN 1 ELSE 0 END),
        dispute_count = dispute_count + (CASE WHEN new.outcome='disputed' THEN 1 ELSE 0 END),
        last_signal_at = new.created_at,
        last_updated = CURRENT_TIMESTAMP
    WHERE pattern_id = new.pattern_id;

    UPDATE pattern_weights
    SET current_threshold = CASE
        WHEN new.outcome = 'paid'
            -- успех: порог ниже (чуть агрессивнее), не ниже 50% от базовой нормы
            THEN MAX(baseline_norm * 0.5, current_threshold * 0.98)
        WHEN new.outcome = 'disputed'
            -- оспорен: порог выше (консервативнее), не выше 200% от базовой нормы
            THEN MIN(baseline_norm * 2.0, current_threshold * 1.05)
        ELSE current_threshold
    END
    WHERE pattern_id = new.pattern_id;
END;

-- Seed: паттерн для кейса ТЧ-20 (ТЭМ2, прогрев/маневровый холостой ход)
INSERT OR IGNORE INTO pattern_weights
    (pattern_id, node_id, description, baseline_norm, current_threshold)
VALUES
    ('fuel_overrun_maneuver_winter', 'TCH-20',
     'Перерасход топлива ТЭМ2 на прогреве и маневровом холостом ходу',
     100.0, 100.0);
