#!/usr/bin/env python3
import json
import os
import hashlib
import urllib.request
import subprocess
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")
TREASURY_FILE = os.path.join(BASE_DIR, "treasury_state.json")

NORM_WARMUP_MINUTES = 90.0
IDLE_CONSUMPTION_KG_H = 42.75
FUEL_PRICE_KZT = 320.0
HOUR_IDLE_COST_KZT = 8500.0

import os as _os; from pathlib import Path as _P
TOKEN = _os.getenv("TELEGRAM_BOT_TOKEN") or (_P(__file__).resolve().parents[1] / "data/bot_token.txt").read_text().strip() if (_P(__file__).resolve().parents[1] / "data/bot_token.txt").exists() else (_P("data/bot_token.txt").read_text().strip() if _P("data/bot_token.txt").exists() else "")
CHAT_ID = 1853566764

def trigger_alarm(msg_text):
    # 1. Экстренное уведомление в Telegram
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        payload = json.dumps({
            "chat_id": CHAT_ID,
            "text": msg_text,
            "parse_mode": "Markdown"
        }).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
    except Exception:
        pass
    
    # 2. Локальный звуковой сигнал и вибрация на устройстве
    try:
        subprocess.run("termux-vibrate -d 1000 -f 2>/dev/null", shell=True)
        subprocess.run("termux-tts-speak 'Внимание, критический слив топлива!' 2>/dev/null", shell=True)
    except Exception:
        pass

def analyze_raw_event(event_type, raw_data):
    loss_kg = 0.0
    loss_kzt = 0.0
    loss_desc = ""
    action = ""
    is_critical_theft = False

    if event_type == "WARMUP_TELEMETRY":
        duration_min = float(raw_data.get("duration_minutes", 0))
        loco_id = raw_data.get("locomotive_id", "Н/Д")
        if duration_min > NORM_WARMUP_MINUTES:
            excess_hours = (duration_min - NORM_WARMUP_MINUTES) / 60.0
            loss_kg = round(excess_hours * IDLE_CONSUMPTION_KG_H, 2)
            loss_kzt = round(loss_kg * FUEL_PRICE_KZT, 2)
            loss_desc = f"Превышение регламента прогрева {loco_id}: факт {duration_min} мин (норма {NORM_WARMUP_MINUTES} мин)."
            action = "Ограничить работу маневрового фонда на ХХ."

    elif event_type == "SHIFT_REPORT":
        reported_hours = float(raw_data.get("reported_hours", 0))
        telemetry_hours = float(raw_data.get("telemetry_hours", 0))
        brigade = raw_data.get("brigade_id", "Н/Д")
        if reported_hours > telemetry_hours:
            ghost_hours = reported_hours - telemetry_hours
            loss_kzt = round(ghost_hours * HOUR_IDLE_COST_KZT, 2)
            loss_desc = f"Приписка табельных часов бригадой {brigade}: наряд {reported_hours} ч, факт {telemetry_hours} ч."
            action = "Перерасчет сменного табеля по фактической телеметрии."

    elif event_type == "FUEL_DROP":
        dropped_liters = float(raw_data.get("volume_liters", 0))
        loco_id = raw_data.get("locomotive_id", "Н/Д")
        loss_kg = round(dropped_liters * 0.85, 2)
        loss_kzt = round(loss_kg * FUEL_PRICE_KZT, 2)
        loss_desc = f"КРИТИЧЕСКИЙ СЛИВ ТОПЛИВА {loco_id}: сброс {dropped_liters} л."
        action = "Акт служебной проверки, блокировка выезда."
        if dropped_liters >= 100.0:
            is_critical_theft = True

    if loss_kzt > 0 or loss_kg > 0:
        fact = commit_anomaly_to_evidence(event_type, raw_data, loss_desc, loss_kg, loss_kzt, action)
        if is_critical_theft and fact:
            fact_hash = fact.get("hash", "")[:16]
            alert_msg = (
                "🚨🚨🚨 *ТРЕВОГА: ЗАФИКСИРОВАН МАССОВЫЙ СЛИВ ТОПЛИВА!*\n\n"
                f"• *Борт:* `{raw_data.get('locomotive_id')}`\n"
                f"• *Объем:* *{raw_data.get('volume_liters')} литров*\n"
                f"• *Прямой ущерб:* `{loss_kzt} KZT`\n"
                f"• *Хэш доказательства:* `{fact_hash}...`\n\n"
                "⚡️ _Срочно направьте службу безопасности на объект!_"
            )
            trigger_alarm(alert_msg)
        return fact
    return None

def commit_anomaly_to_evidence(event_type, raw_data, desc, loss_kg, loss_kzt, action):
    report = {
        "meta": {
            "object_name": "Эксплуатационное локомотивное депо Костанай (ТЧ-20)",
            "pilot_id": "PILOT-A18-KZ-2026-001",
            "generated_at": datetime.now(timezone.utc).isoformat()
        },
        "integrity": {"events_count": 0, "latest_hash": ""},
        "facts": [],
        "loss_zones": []
    }

    if os.path.exists(REPORT_FILE):
        try:
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                report = json.load(f)
        except Exception:
            pass

    prev_hash = report.get("integrity", {}).get("latest_hash", "0" * 64)
    event_str = f"{json.dumps(raw_data, sort_keys=True)}|{prev_hash}"
    event_hash = hashlib.sha256(event_str.encode()).hexdigest()

    fact_entry = {
        "id": f"EV-{len(report['facts']) + 1:03d}",
        "type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "hash": event_hash,
        "prev_hash": prev_hash,
        "details": raw_data
    }
    report["facts"].append(fact_entry)

    loss_entry = {
        "title": desc,
        "proven_loss": loss_kg if loss_kg > 0 else (loss_kzt / HOUR_IDLE_COST_KZT),
        "unit": "кг ДТ" if loss_kg > 0 else "машино-часов",
        "financial_damage_kzt": loss_kzt,
        "corrective_action": action
    }
    report["loss_zones"].append(loss_entry)

    report["integrity"]["events_count"] = len(report["facts"])
    report["integrity"]["latest_hash"] = event_hash
    report["meta"]["report_sha256"] = hashlib.sha256(json.dumps(report, ensure_ascii=False).encode()).hexdigest()

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # Автоматический пересчет Казны
    treasury_script = os.path.join(BASE_DIR, "treasury_engine.py")
    subprocess.run(f"python3 '{treasury_script}' > /dev/null 2>&1", shell=True, check=False)
    
    return fact_entry

if __name__ == "__main__":
    print("a18_heuristic_engine: модуль скомпилирован и готов к работе.")
