import os
import requests
import urllib.parse
from pathlib import Path
from commercial.slavic_matrix.artifact_issuer import ArtifactIssuer
from commercial.gateway.order_manager import mark_paid
from commercial.gateway.certificate_renderer import CertificateRenderer

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
issuer = ArtifactIssuer()
renderer = CertificateRenderer()

def process_bot_input(cid: int, text: str, token: str, kaspi_phone: str) -> bool:
    txt = text.strip()
    api_url = f"https://api.telegram.org/bot{token}"

    # 1. Подтверждение оплаты: /confirm_SEAL или /paid_SEAL
    if txt.startswith("/confirm_") or txt.startswith("/paid_"):
        parts = txt.split("_", 1)
        seal = parts[1].strip() if len(parts) > 1 else ""
        if mark_paid(seal):
            import sqlite3
            with sqlite3.connect(ROOT_DIR / "antivavilon.db") as conn:
                full_seal = conn.execute("SELECT seal FROM commercial_artifacts WHERE seal LIKE ? ORDER BY id DESC LIMIT 1", (f"{seal}%",)).fetchone()[0]
            cert_path = renderer.render(full_seal)
            msg = (
                f"✅ *ОПЛАТА ПОДТВЕРЖДЕНА (5000 KZT)*\n"
                f"Пломба: `{seal[:16]}...`\n"
                f"Статус: `PAID` в WAL-реестре узла."
            )
            requests.post(f"{api_url}/sendMessage", json={"chat_id": cid, "text": msg, "parse_mode": "Markdown"}, timeout=15)
            with open(cert_path, "rb") as doc:
                requests.post(f"{api_url}/sendDocument", data={"chat_id": cid, "caption": "📜 Официальный суверенный паспорт артефакта"}, files={"document": doc}, timeout=30)
            return True
        else:
            requests.post(f"{api_url}/sendMessage", json={"chat_id": cid, "text": "❌ Пломба не найдена в базе данных."}, timeout=10)
            return True

    # 2. Если введено имя (одно слово или фраза, не начинающаяся со слэша)
    if not txt.startswith("/") and len(txt) >= 2:
        name = txt.split()[0].capitalize()
        order = issuer.issue_passport(name, 5000)
        seal = order["seal"]
        short_seal = seal[:16]
        analysis = order["analysis"]

        clean_phone = kaspi_phone.replace("+", "").replace(" ", "").replace("-", "")
        comment = urllib.parse.quote(f"A18-{short_seal[:8]}")
        kaspi_url = f"https://kaspi.kz/pay/{clean_phone}?amount=5000&comment={comment}"

        msg = (
            f"⚡️ *СУВЕРЕННЫЙ ПАСПОРТ ИМЕНИ (0+0=1)*\n\n"
            f"👤 Имя: *{name}*\n"
            f"• Буквица: `{analysis.get('bukvy_chain', '')}`\n"
            f"• Мера: *{analysis.get('slavic_measure', '')}*\n"
            f"• Сутевое Коло: *{analysis.get('root_value', 1)}*\n\n"
            f"🔐 Пломба: `{short_seal}...`\n"
            f"Сумма: *5 000 KZT*\n\n"
            f"Для вечной фиксации в WAL-реестре узла и получения SVG-сертификата оплатите через Kaspi:"
        )

        markup = {
            "inline_keyboard": [
                [{"text": "💳 Оплатить 5 000 KZT в Kaspi", "url": kaspi_url}],
                [{"text": "✅ Подтвердить платёж", "callback_data": f"confirm_{short_seal}"}]
            ]
        }

        requests.post(f"{api_url}/sendMessage", json={
            "chat_id": cid,
            "text": msg,
            "parse_mode": "Markdown",
            "reply_markup": markup
        }, timeout=15)
        return True

    return False
