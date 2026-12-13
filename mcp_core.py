import sqlite3
import hashlib
import json
import re
import csv
import os
from datetime import datetime, timezone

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
        reset_month TEXT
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
    """)
    cur_month = datetime.now(timezone.utc).strftime("%Y-%m")
    cur.execute("INSERT OR IGNORE INTO api_keys VALUES (?, ?, ?, ?, 0, ?)", ("demo_free_key", "Public Demo Tier", "free", 5, cur_month))
    cur.execute("INSERT OR IGNORE INTO api_keys VALUES (?, ?, ?, ?, 0, ?)", ("a18_pro_2026", "B2B Pilot Client", "pro", 10000, cur_month))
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

def evaluate_fuel_shift(api_key: str, params: dict) -> dict:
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
    if used >= key_row["monthly_limit"]:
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
        "tier_remaining": key_row["monthly_limit"] - (used + 1)
    }

    proof_payload = f"{ts}|{api_key}|{idem_key}|{json.dumps(verdict, sort_keys=True)}"
    sha256_proof = hashlib.sha256(proof_payload.encode("utf-8")).hexdigest()
    verdict["sha256_proof"] = sha256_proof

    cur.execute("INSERT INTO audit_ledger (ts_utc, api_key, idempotency_key, vehicle_code, input_json, result_json, sha256_proof) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (ts, api_key, idem_key, v_code, json.dumps(params, ensure_ascii=False), json.dumps(verdict, ensure_ascii=False), sha256_proof))
    cur.execute("UPDATE api_keys SET used_count = ?, reset_month = ? WHERE api_key = ?", (used + 1, cur_month, api_key))
    conn.commit()
    conn.close()
    return verdict

if __name__ == "__main__":
    init_db()
    print("[OK] База a18_core.db инициализирована.")


def audit_waybills_batch(api_key: str, params: dict) -> dict:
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
        idem_material = {"batch_row": index, "shift": shift}
        idem_key = hashlib.sha256(json.dumps(idem_material, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        verdict = evaluate_fuel_shift(api_key, {**shift, "idempotency_key": idem_key})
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
