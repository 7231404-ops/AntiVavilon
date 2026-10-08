#!/usr/bin/env python3
import hashlib
import datetime
import sys
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE_DIR))

from control.bot_gateway import send_message_idempotent

FLAG = BASE_DIR / "status" / "ESCALATION.active"

def main():
    if not FLAG.exists():
        return
    now = datetime.datetime.now()
    # Ключ с окном \~10 минут, чтобы не спамить чаще
    slot = now.strftime("%Y-%m-%d_%H_%M")[:-1]  # обрезаем последнюю цифру минут
    key = hashlib.sha256(f"escalation_repeat_{slot}".encode()).hexdigest()
    text = (
        "🚨 <b>ПОВТОР ЭСКАЛАЦИИ</b>\n"
        f"Время: <code>{now.strftime('%Y-%m-%d %H:%M')}</code>\n"
        "Флаг <code>ESCALATION.active</code> всё ещё поднят.\n"
        "Подтвердите получение командой <b>/ack</b>."
    )
    send_message_idempotent(text, idempotency_key=key, topic="incident.escalated")

if __name__ == "__main__":
    main()
