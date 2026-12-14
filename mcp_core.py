import sqlite3
import hashlib
import json
import re
import csv
import os
from datetime import datetime, timezone, timedelta
import secrets

DB_PATH = "/data/data/com.termux/files/home/AntiVavilon/a18_core.db"

_CYRILLIC_TO_LATIN = str.maketrans({
    "А": "A", "Б": "B", "В": "V", "Г": "G", "Д": "D", "Е": "E",
    "Ё": "E", "Ж": "ZH", "З": "Z", "И": "I", "Й": "I", "К": "K",
    "Л": "L", "М": "M", "Н": "N", "О": "O", "П": "P", "Р": "R",
    "С": "S", "Т": "T", "У": "U", "Ф": "F", "Х": "KH", "Ц": "TS",
    "Ч": "CH", "Ш": "SH", "Щ": "SHCH", "Ъ": "", "Ы": "Y", "Ь": "",
    "Э": "E", "Ю": "YU", "Я": "YA",
})


def normalize_vehicle_code(value) -> str:
    code = str(value or "").strip().upper().translate(_CYRILLIC_TO_LATIN)
    return re.sub(r"_+", "_", re.sub(r"[\s-]+", "_", code)).strip("_")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS api_keys (
        api_key TEXT PRIMARY KEY,
        client_name TEXT,
        tier TEXT,
        monthly_limit INTEGER,
        used_count INTEGER DEFAULT 0,
        reset_month TEXT,
        key_id TEXT UNIQUE,
        is_active INTEGER NOT NULL DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS fuel_norms_kz (
        vehicle_code TEXT PRIMARY KEY,
        model_name TEXT,
        base_norm_l100km REAL,
        unit TEXT,
        winter_coeff REAL
    );
    CREATE TABLE IF NOT EXISTS audit_ledger (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts_utc TEXT,
        api_key TEXT,
        idempotency_key TEXT UNIQUE,
        vehicle_code TEXT,
        input_json TEXT,
        result_json TEXT,
        sha256_proof TEXT
    );
    CREATE TABLE IF NOT EXISTS knowledge_gaps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts_utc TEXT,
        api_key TEXT,
        requested_vehicle TEXT,
        raw_params TEXT
    );
    CREATE TABLE IF NOT EXISTS billing_reservations (
        key_id TEXT NOT NULL,
        idempotency_key TEXT NOT NULL,
        tool_name TEXT NOT NULL,
        request_sha256 TEXT NOT NULL,
        units_reserved INTEGER NOT NULL CHECK (units_reserved >= 0),
        created_at TEXT NOT NULL,
        PRIMARY KEY (key_id, idempotency_key)
    );
    CREATE TABLE IF NOT EXISTS billing_ledger (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        key_id TEXT NOT NULL,
        tool_name TEXT NOT NULL,
        units_charged INTEGER NOT NULL CHECK (units_charged >= 0),
        balance_after INTEGER NOT NULL,
        checkpoint_sha256 TEXT NOT NULL,
        idempotency_key TEXT NOT NULL,
        request_sha256 TEXT NOT NULL,
        result_json TEXT NOT NULL,
        UNIQUE (key_id, idempotency_key)
    );
    CREATE TRIGGER IF NOT EXISTS billing_ledger_no_update
    BEFORE UPDATE ON billing_ledger BEGIN
        SELECT RAISE(ABORT, 'billing_ledger is append-only');
    END;
    CREATE TRIGGER IF NOT EXISTS billing_ledger_no_delete
    BEFORE DELETE ON billing_ledger BEGIN
        SELECT RAISE(ABORT, 'billing_ledger is append-only');
    END;
    """)
    columns = {row[1] for row in cur.execute("PRAGMA table_info(api_keys)")}
    if "key_id" not in columns:
        cur.execute("ALTER TABLE api_keys ADD COLUMN key_id TEXT")
    if "expires_at" not in columns:
        cur.execute("ALTER TABLE api_keys ADD COLUMN expires_at TEXT")
    if "tg_chat_id" not in columns:
        cur.execute("ALTER TABLE api_keys ADD COLUMN tg_chat_id TEXT")
    if "is_active" not in columns:
        cur.execute("ALTER TABLE api_keys ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1")
    for row in cur.execute("SELECT api_key FROM api_keys WHERE key_id IS NULL OR key_id = ''").fetchall():
        key_id = hashlib.sha256(row[0].encode("utf-8")).hexdigest()[:24]
        cur.execute("UPDATE api_keys SET key_id = ? WHERE api_key = ?", (key_id, row[0]))
    cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS api_keys_key_id_idx ON api_keys(key_id)")
    cur_month = datetime.now(timezone.utc).strftime("%Y-%m")
    for api_key, client_name, tier, monthly_limit in (
        ("demo_free_key", "Public Demo Tier", "free", 5),
        ("a18_demo_free_key", "A18 Billing Demo", "free", 5),
        ("a18_pro_2026", "B2B Pilot Client", "pro", 10000),
    ):
        cur.execute(
            "INSERT OR IGNORE INTO api_keys (api_key, client_name, tier, monthly_limit, used_count, reset_month, key_id, is_active) VALUES (?, ?, ?, ?, 0, ?, ?, 1)",
            (api_key, client_name, tier, monthly_limit, cur_month, hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:24]),
        )
    norms = [
        ("KAMAZ_65115", "КАМАЗ-65115 (самосвал)", 34.0, "100km", 1.15),
        ("MTZ_82", "МТЗ-82.1 Беларус", 6.2, "mch", 1.12),
        ("TEM2", "Тепловоз ТЭМ2 (маневровый)", 18.5, "mch", 1.18),
        ("GAZEL_NEXT", "ГАЗель Next (дизель)", 11.5, "100km", 1.12),
        ("SCANIA_R440", "Scania R440 (тягач)", 31.0, "100km", 1.14),
    ]
    cur.executemany("INSERT OR IGNORE INTO fuel_norms_kz VALUES (?, ?, ?, ?, ?)", norms)
    conn.commit()
    conn.close()

def reserve_quota(api_key: str, tool_name: str, units: int, idempotency_key: str, request_sha256: str) -> dict:
    """Atomically reserve estimated units before work starts or return a saved replay."""
    init_db()
    conn = sqlite3.connect(DB_PATH, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("BEGIN IMMEDIATE")
    cur_month = datetime.now(timezone.utc).strftime("%Y-%m")
    key_row = cur.execute("SELECT * FROM api_keys WHERE api_key = ?", (api_key,)).fetchone()
    if not key_row:
        conn.rollback(); conn.close()
        return {"ok": False, "billing_code": "KEY_INVALID", "balance_remaining": 0, "required_units": units}
    used = key_row["used_count"] if key_row["reset_month"] == cur_month else 0
    balance = max(0, int(key_row["monthly_limit"]) - used)
    if not key_row["is_active"]:
        conn.rollback(); conn.close()
        return {"ok": False, "billing_code": "KEY_INACTIVE", "balance_remaining": balance, "required_units": units}
    exp_raw = key_row["expires_at"] if "expires_at" in key_row.keys() else None
    if exp_raw:
        try:
            exp_dt = datetime.fromisoformat(exp_raw)
            if datetime.now(timezone.utc) >= exp_dt:
                cur.execute("UPDATE api_keys SET is_active = 0 WHERE api_key = ?", (api_key,))
                conn.commit(); conn.close()
                return {"ok": False, "billing_code": "TRIAL_EXPIRED", "balance_remaining": 0, "required_units": units}
        except ValueError:
            pass
    prior = cur.execute(
        "SELECT request_sha256, result_json FROM billing_ledger WHERE key_id = ? AND idempotency_key = ?",
        (key_row["key_id"], idempotency_key),
    ).fetchone()
    if prior:
        conn.commit(); conn.close()
        if prior["request_sha256"] != request_sha256:
            return {"ok": False, "billing_code": "IDEMPOTENCY_CONFLICT", "balance_remaining": balance, "required_units": units}
        saved = json.loads(prior["result_json"])
        saved.setdefault("billing", {})["units_charged"] = 0
        saved["billing"]["balance_remaining"] = balance
        saved["billing"]["idempotent_replay"] = True
        return {"ok": True, "duplicate": True, "balance_remaining": balance, "result": saved}
    pending = cur.execute(
        "SELECT request_sha256 FROM billing_reservations WHERE key_id = ? AND idempotency_key = ?",
        (key_row["key_id"], idempotency_key),
    ).fetchone()
    if pending:
        conn.rollback(); conn.close()
        code = "BILLING_IN_PROGRESS" if pending["request_sha256"] == request_sha256 else "IDEMPOTENCY_CONFLICT"
        return {"ok": False, "billing_code": code, "balance_remaining": balance, "required_units": units}
    reserved = cur.execute(
        "SELECT COALESCE(SUM(units_reserved), 0) FROM billing_reservations WHERE key_id = ?",
        (key_row["key_id"],),
    ).fetchone()[0]
    available = max(0, balance - int(reserved))
    if units > available:
        conn.rollback(); conn.close()
        return {"ok": False, "billing_code": "QUOTA_EXHAUSTED", "balance_remaining": available, "required_units": units}
    cur.execute(
        "INSERT INTO billing_reservations (key_id, idempotency_key, tool_name, request_sha256, units_reserved, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (key_row["key_id"], idempotency_key, tool_name, request_sha256, units, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit(); conn.close()
    return {"ok": True, "duplicate": False, "balance_remaining": available - units}


def release_quota(api_key: str, idempotency_key: str) -> None:
    init_db()
    with sqlite3.connect(DB_PATH, timeout=10) as conn:
        conn.execute(
            "DELETE FROM billing_reservations WHERE key_id = (SELECT key_id FROM api_keys WHERE api_key = ?) AND idempotency_key = ?",
            (api_key, idempotency_key),
        )


def finalize_quota(api_key: str, tool_name: str, units: int, idempotency_key: str, request_sha256: str, result: dict) -> dict:
    """Charge actual checked units and append the immutable result/checkpoint."""
    init_db()
    conn = sqlite3.connect(DB_PATH, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("BEGIN IMMEDIATE")
    key_row = cur.execute("SELECT * FROM api_keys WHERE api_key = ?", (api_key,)).fetchone()
    reservation = cur.execute(
        "SELECT * FROM billing_reservations WHERE key_id = ? AND idempotency_key = ?",
        (key_row["key_id"], idempotency_key),
    ).fetchone() if key_row else None
    if not key_row or not reservation:
        conn.rollback(); conn.close()
        raise RuntimeError("Billing reservation is missing")
    if reservation["request_sha256"] != request_sha256 or units > reservation["units_reserved"]:
        conn.rollback(); conn.close()
        raise RuntimeError("Billing reservation does not match the completed request")
    cur_month = datetime.now(timezone.utc).strftime("%Y-%m")
    used = key_row["used_count"] if key_row["reset_month"] == cur_month else 0
    other_reserved = cur.execute(
        "SELECT COALESCE(SUM(units_reserved), 0) FROM billing_reservations WHERE key_id = ? AND idempotency_key != ?",
        (key_row["key_id"], idempotency_key),
    ).fetchone()[0]
    balance_after = max(0, int(key_row["monthly_limit"]) - used - units - int(other_reserved))
    charged_result = json.loads(json.dumps(result, ensure_ascii=False))
    charged_result["billing"] = {
        "units_charged": units,
        "balance_remaining": balance_after,
        "idempotent_replay": False,
    }
    checkpoint = result.get("batch_sha256") or result.get("sha256_proof")
    if not checkpoint:
        checkpoint = hashlib.sha256(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    result_json = json.dumps(charged_result, ensure_ascii=False, sort_keys=True)
    cur.execute(
        "INSERT INTO billing_ledger (timestamp, key_id, tool_name, units_charged, balance_after, checkpoint_sha256, idempotency_key, request_sha256, result_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (datetime.now(timezone.utc).isoformat(), key_row["key_id"], tool_name, units, balance_after, checkpoint, idempotency_key, request_sha256, result_json),
    )
    cur.execute("UPDATE api_keys SET used_count = ?, reset_month = ? WHERE api_key = ?", (used + units, cur_month, api_key))
    cur.execute("DELETE FROM billing_reservations WHERE key_id = ? AND idempotency_key = ?", (key_row["key_id"], idempotency_key))
    conn.commit(); conn.close()
    return charged_result


def batch_units(params: dict) -> int:
    """Return the preflight upper bound; final billing uses successful checks."""
    if isinstance(params.get("rows"), list):
        return len(params["rows"])
    if params.get("csv_path"):
        csv_path = os.path.realpath(os.fspath(params["csv_path"]))
        allowed_dir = os.path.realpath(os.path.dirname(__file__))
        if os.path.commonpath((allowed_dir, csv_path)) != allowed_dir or not csv_path.lower().endswith(".csv"):
            raise ValueError("csv_path должен указывать на CSV-файл внутри каталога приложения.")
        with open(csv_path, newline="", encoding="utf-8-sig") as handle:
            return sum(1 for _ in csv.DictReader(handle))
    raise ValueError("Передайте rows или csv_path.")


def evaluate_fuel_shift(api_key: str, params: dict, track_usage: bool = True) -> dict:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur_month = datetime.now(timezone.utc).strftime("%Y-%m")
    key_row = cur.execute("SELECT * FROM api_keys WHERE api_key = ?", (api_key,)).fetchone()
    if not key_row:
        conn.close()
        return {"status": "error", "code": 401, "message": "Неверный API-ключ. Получите ключ на a18.systems"}

    used = key_row["used_count"] if key_row["reset_month"] == cur_month else 0
    if not key_row["is_active"]:
        conn.close()
        return {"status": "error", "code": 403, "message": "API-ключ неактивен."}
    if track_usage and used >= key_row["monthly_limit"]:
        conn.close()
        return {"status": "limit_exceeded", "code": 402, "message": f"Лимит тарифа '{key_row['tier']}' ({key_row['monthly_limit']} проверок/мес) исчерпан."}

    idem_key = str(params.get("idempotency_key") or hashlib.md5(json.dumps(params, sort_keys=True).encode()).hexdigest())
    existing = cur.execute("SELECT result_json FROM audit_ledger WHERE idempotency_key = ?", (idem_key,)).fetchone()
    if existing:
        conn.close()
        cached = json.loads(existing["result_json"])
        cached["cached_idempotent"] = True
        return cached

    v_code = normalize_vehicle_code(params.get("vehicle_code", ""))
    norm = cur.execute("SELECT * FROM fuel_norms_kz WHERE vehicle_code = ?", (v_code,)).fetchone()
    ts = datetime.now(timezone.utc).isoformat()

    if not norm:
        cur.execute("INSERT INTO knowledge_gaps (ts_utc, api_key, requested_vehicle, raw_params) VALUES (?, ?, ?, ?)",
                    (ts, api_key, v_code, json.dumps(params, ensure_ascii=False)))
        conn.commit()
        conn.close()
        return {"status": "not_in_catalog", "message": f"Техника '{v_code}' не найдена в закрытом справочнике. Запрос зафиксирован для инженеров A18 Systems."}

    work_val = float(params.get("work_value", 0))
    fact_liters = float(params.get("fact_liters", 0))
    temp_c = float(params.get("temp_c", 0))

    is_winter = temp_c <= -5.0
    coeff = norm["winter_coeff"] if is_winter else 1.0
    if temp_c <= -20.0:
        coeff += 0.05

    divider = 100.0 if norm["unit"] == "100km" else 1.0
    expected_liters = round((work_val / divider) * norm["base_norm_l100km"] * coeff, 2)
    diff_liters = round(fact_liters - expected_liters, 2)
    diff_pct = round((diff_liters / expected_liters * 100.0), 1) if expected_liters > 0 else 0.0

    if diff_pct > 10.0:
        risk = "ВЫСОКИЙ (вероятный слив или погрешность ТРК)"
    elif diff_pct > 3.0:
        risk = "СРЕДНИЙ (требуется сверка путевого листа)"
    else:
        risk = "НОРМА"

    verdict = {
        "status": "ok",
        "vehicle": norm["model_name"],
        "expected_liters": expected_liters,
        "fact_liters": fact_liters,
        "overrun_liters": diff_liters,
        "overrun_pct": diff_pct,
        "winter_mode_applied": is_winter,
        "risk_level": risk,
        "tier_remaining": key_row["monthly_limit"] - (used + (1 if track_usage else 0))
    }

    proof_payload = f"{ts}|{api_key}|{idem_key}|{json.dumps(verdict, sort_keys=True)}"
    sha256_proof = hashlib.sha256(proof_payload.encode("utf-8")).hexdigest()
    verdict["sha256_proof"] = sha256_proof

    cur.execute("INSERT INTO audit_ledger (ts_utc, api_key, idempotency_key, vehicle_code, input_json, result_json, sha256_proof) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (ts, api_key, idem_key, v_code, json.dumps(params, ensure_ascii=False), json.dumps(verdict, ensure_ascii=False), sha256_proof))
    if track_usage:
        cur.execute("UPDATE api_keys SET used_count = ?, reset_month = ? WHERE api_key = ?", (used + 1, cur_month, api_key))
    conn.commit()
    conn.close()
    return verdict

if __name__ == "__main__":
    init_db()
    print("[OK] База a18_core.db инициализирована.")


def audit_waybills_batch(api_key: str, params: dict, track_usage: bool = True) -> dict:
    """Audit waybill rows using the same per-shift ledger and fuel norms."""
    if "rows" in params:
        rows = params["rows"]
        if not isinstance(rows, list):
            return {"status": "error", "message": "rows должен быть массивом записей."}
    elif params.get("csv_path"):
        try:
            csv_path = os.path.realpath(os.fspath(params["csv_path"]))
            allowed_dir = os.path.realpath(os.path.dirname(__file__))
            if os.path.commonpath((allowed_dir, csv_path)) != allowed_dir or not csv_path.lower().endswith(".csv"):
                raise ValueError("csv_path должен указывать на CSV-файл внутри каталога приложения.")
            with open(csv_path, newline="", encoding="utf-8-sig") as handle:
                rows = list(csv.DictReader(handle))
        except (OSError, TypeError, ValueError, csv.Error) as exc:
            return {"status": "error", "message": f"Не удалось прочитать csv_path: {exc}"}
    else:
        return {"status": "error", "message": "Передайте rows или csv_path."}

    report = {
        "status": "ok",
        "total_rows": len(rows),
        "total_expected_liters": 0.0,
        "total_fact_liters": 0.0,
        "total_overrun_liters": 0.0,
        "total_loss_kzt": 0.0,
        "high_risk_anomalies": [],
        "unknown_vehicles": [],
        "row_results": [],
    }
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            report["status"] = "partial"
            report["row_results"].append({"row": index, "status": "error", "message": "Запись должна быть объектом."})
            continue
        required = ("date", "vehicle_code", "work_value", "fact_liters", "temp_c")
        missing = [field for field in required if field not in row or row[field] in (None, "")]
        if missing:
            report["status"] = "partial"
            report["row_results"].append({"row": index, "status": "error", "message": "Отсутствуют поля: " + ", ".join(missing)})
            continue
        vehicle_code = normalize_vehicle_code(row["vehicle_code"])
        shift = {key: row[key] for key in required}
        shift["vehicle_code"] = vehicle_code
        try:
            price = float(row.get("price_per_liter") or 0)
            shift["work_value"] = float(row["work_value"])
            shift["fact_liters"] = float(row["fact_liters"])
            shift["temp_c"] = float(row["temp_c"])
            if price < 0:
                raise ValueError("price_per_liter не может быть отрицательной")
        except (TypeError, ValueError) as exc:
            report["status"] = "partial"
            report["row_results"].append({"row": index, "status": "error", "message": str(exc)})
            continue
        idem_material = {
            "batch_idempotency_key": params.get("idempotency_key"),
            "batch_row": index,
            "shift": shift,
        }
        idem_key = hashlib.sha256(json.dumps(idem_material, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        verdict = evaluate_fuel_shift(api_key, {**shift, "idempotency_key": idem_key}, track_usage=track_usage)
        entry = {"row": index, "date": str(row["date"]), "vehicle_code": vehicle_code, "price_per_liter": price, **verdict}
        entry["sha256_checkpoint"] = verdict.get("sha256_proof", idem_key)
        report["row_results"].append(entry)
        if verdict.get("status") == "not_in_catalog":
            unknown = {"row": index, "date": str(row["date"]), "vehicle_code": vehicle_code, "sha256_checkpoint": idem_key}
            report["unknown_vehicles"].append(unknown)
            continue
        if verdict.get("status") != "ok":
            report["status"] = "partial"
            continue
        expected = float(verdict["expected_liters"])
        fact = float(verdict["fact_liters"])
        overrun = max(0.0, float(verdict["overrun_liters"]))
        report["total_expected_liters"] += expected
        report["total_fact_liters"] += fact
        report["total_overrun_liters"] += overrun
        report["total_loss_kzt"] += overrun * price
        if str(verdict.get("risk_level", "")).startswith("ВЫСОКИЙ"):
            report["high_risk_anomalies"].append(entry)

    for key in ("total_expected_liters", "total_fact_liters", "total_overrun_liters", "total_loss_kzt"):
        report[key] = round(report[key], 2)
    canonical_report = json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    report["batch_sha256"] = hashlib.sha256(canonical_report.encode("utf-8")).hexdigest()
    return report


def provision_trial_key(tg_chat_id: str, client_name: str = "", days: int = 7, limit: int = 500) -> dict:
    """Создаёт ключ триала на 7 дней без автопродления и скрытых списаний."""
    init_db()
    now = datetime.now(timezone.utc)
    expires_at = (now + timedelta(days=days)).isoformat()
    cur_month = now.strftime("%Y-%m")
    api_key = "a18_trial_" + secrets.token_hex(12)
    key_id = "TRIAL-" + secrets.token_hex(4).upper()
    label = client_name.strip() or f"TG_{tg_chat_id}"
    with sqlite3.connect(DB_PATH, timeout=10) as conn:
        conn.execute(
            """INSERT INTO api_keys
               (api_key, client_name, tier, monthly_limit, used_count, reset_month, key_id, is_active, expires_at, tg_chat_id)
               VALUES (?, ?, 'TRIAL_7D', ?, 0, ?, ?, 1, ?, ?)""",
            (api_key, label, limit, cur_month, key_id, expires_at, str(tg_chat_id)),
        )
    return {
        "api_key": api_key,
        "key_id": key_id,
        "tier": "TRIAL_7D",
        "limit": limit,
        "expires_at": expires_at,
    }
