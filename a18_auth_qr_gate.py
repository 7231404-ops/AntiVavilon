#!/usr/bin/env python3
# A18 OS - Auth QR Gate & Security Token Generator

import secrets
from datetime import datetime

def generate_security_token(user_role="Инженер ТЧ-20 Костанай"):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    token = secrets.token_hex(8).upper()
    pass_id = f"PASS-{secrets.randbelow(8999) + 1000}"
    
    report = [
        f"🔐 <b>A18 SECURITY AUTH GATE</b>",
        f"⏰ <i>Сформировано: {now}</i>\n",
        f"👤 <b>Профиль доступа:</b> {user_role}",
        f"🆔 <b>Номер пропуска:</b> <code>{pass_id}</code>",
        f"🔑 <b>Одноразовый токен:</b> <code>A18-{token}</code>\n",
        f"📲 <i>Для активации отправьте токен боту или отсканируйте QR-код на терминале депо.</i>",
        f"🛡️ <i>Статус Writer Authority Gate: ВАЛИДЕН (Срок: 24 часа)</i>"
    ]
    return "\n".join(report)

if __name__ == "__main__":
    print(generate_security_token())
