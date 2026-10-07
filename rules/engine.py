#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 5: Declarative Automation Engine
Обрабатывает события шины согласно декларативным правилам.
"""
import sys
import json
import urllib.request
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE_DIR))

from core.event_bus import get_pending, ack
from core.audit import record_audit

RULES_FILE = BASE_DIR / "rules/triggers.json"
ENV_FILE = BASE_DIR / ".control_channel.env"

def load_env():
    conf = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                conf[k.strip()] = v.strip().strip('"').strip("'").strip()
    return conf

def send_tg_message(text: str):
    conf = load_env()
    token = conf.get("SALES_BOT_TOKEN") or conf.get("TELEGRAM_BOT_TOKEN")
    chat_id = conf.get("CONTROL_CHAT_ID") or conf.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=15)
    except Exception as e:
        print(f"[!] Ошибка отправки TG: {e}")

def check_condition(payload: dict, cond: dict) -> bool:
    if not cond:
        return True
    field = cond.get("field")
    op = cond.get("operator")
    target = cond.get("value")
    actual = payload.get(field)
    
    if actual is None:
        return False
    if op == ">":
        return actual > target
    elif op == "<":
        return actual < target
    elif op == "==":
        return actual == target
    elif op == "!=":
        return actual != target
    return False

def execute_action(action: str, payload: dict):
    if action == "telegram.notify_pulse":
        msg = (
            f"📡 <b>СИСТЕМНЫЙ ПУЛЬС ЦИТАДЕЛИ А18</b>\n"
            f"<i>Локация: {payload.get('location')}</i>\n\n"
            f"• Статус: <b>{payload.get('status')}</b>\n"
            f"• Диск свободно: <b>{payload.get('disk_free_gb')} GB</b> ({payload.get('disk_used_pct')}% занято)\n"
            f"• ОЗУ доступно: <b>{payload.get('mem_available_mb')} MB</b>\n"
            f"• Время: <code>{payload.get('timestamp')}</code>"
        )
        send_tg_message(msg)
        record_audit("ACTION_TG_PULSE_SENT", {"status": "delivered"})
    elif action == "system.disk_cleaner":
        cleaner_script = BASE_DIR / "scripts/disk_cleaner.sh"
        if cleaner_script.exists():
            import subprocess
            subprocess.run(["bash", str(cleaner_script)])
            record_audit("ACTION_AUTO_CLEANUP", {"reason": "disk_threshold_exceeded"})

def run_engine():
    if not RULES_FILE.exists():
        return
    rules = json.loads(RULES_FILE.read_text(encoding="utf-8"))
    events = get_pending()
    
    for ev in events:
        ev_id = ev["id"]
        topic = ev["topic"]
        payload = ev["payload"]
        
        for rule in rules:
            if rule["event"] == topic:
                if check_condition(payload, rule.get("condition", {})):
                    print(f"[*] Сработало правило: {rule['id']} -> {rule['action']}")
                    execute_action(rule["action"], payload)
        ack(ev_id)

if __name__ == "__main__":
    run_engine()
