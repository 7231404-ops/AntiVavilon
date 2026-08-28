#!/usr/bin/env python3
"""
AntiVavilon — Market Validation Guard
Модуль контроля статуса и логов stage.diff
+ Telegram-уведомления при новых событиях
"""

import sys
import json
import os
import argparse
import requests
from datetime import datetime, timezone


# ----------- Telegram конфигурация (можно переопределить через env) ------------
TELEGRAM_TOKEN = os.environ.get("A18_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
TELEGRAM_CHAT_ID = os.environ.get("A18_CHAT_ID", "YOUR_CHAT_ID_HERE")


def send_telegram_alert(text: str):
    """Отправляет сообщение в Telegram, если настроены токен и chat_id."""
    if TELEGRAM_TOKEN == "YOUR_BOT_TOKEN_HERE" or TELEGRAM_CHAT_ID == "YOUR_CHAT_ID_HERE":
        return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": text,
            "parse_mode": "HTML"
        }
        requests.post(url, json=payload, timeout=10)
    except Exception:
        pass


def safe_parse_iso(ts: str) -> datetime:
    if ts.endswith('Z') and ('+' in ts or '-' in ts[10:]):
        ts = ts[:-1]
    ts = ts.replace('Z', '+00:00')
    return datetime.fromisoformat(ts)


def cmd_status(send_alerts=True):
    now = datetime.now(timezone.utc)
    found_any = False
    alerts_sent = 0

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            p = json.loads(line)
        except json.JSONDecodeError:
            continue

        ts_str = p.get("timestamp")
        if not ts_str:
            continue

        try:
            event_time = safe_parse_iso(ts_str)
        except ValueError:
            continue

        if (now - event_time).total_seconds() < 3600:
            found_any = True
            event = p.get("event", "UNKNOWN")
            impact = p.get("impact", "N/A")
            root_cause = p.get("root_cause", "не указана")
            action = p.get("action_taken", "")
            output_line = f"[{ts_str}] {event}: {impact} (Причина: {root_cause})"
            print(output_line)

            if send_alerts:
                alert_text = (
                    f"<b>⚠️ Новое событие A18</b>\n"
                    f"<b>Время:</b> {ts_str}\n"
                    f"<b>Тип:</b> {event}\n"
                    f"<b>Влияние:</b> {impact}\n"
                    f"<b>Причина:</b> {root_cause}\n"
                    f"<b>Действие:</b> {action}"
                )
                send_telegram_alert(alert_text)
                alerts_sent += 1

    if not found_any:
        print("За последний час значимых событий не найдено.")
    elif alerts_sent > 0:
        print(f"Отправлено {alerts_sent} уведомлений в Telegram.")


def cmd_log(limit: int = 10):
    data = sys.stdin.read()
    if not data.strip():
        print("Нет данных для отображения.")
        return
    lines = data.strip().splitlines()
    recent = [line for line in lines if line.strip()][-limit:]
    for line in recent:
        try:
            rec = json.loads(line)
            print(json.dumps(rec, indent=2, ensure_ascii=False))
        except json.JSONDecodeError:
            print(f"⚠️ Невалидная JSON-строка: {line}")


def main():
    parser = argparse.ArgumentParser(description="Railway Market Validation Guard")
    sub = parser.add_subparsers(dest="command")

    status_parser = sub.add_parser("status", help="Показать события за последний час")
    status_parser.add_argument("--no-alert", action="store_true", help="Отключить Telegram-уведомления")

    log_parser = sub.add_parser("log", help="Показать последние записи лога")
    log_parser.add_argument("--limit", type=int, default=10, help="Количество записей")

    args = parser.parse_args()

    if args.command == "status":
        cmd_status(send_alerts=not args.no_alert)
    elif args.command == "log":
        cmd_log(args.limit)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
