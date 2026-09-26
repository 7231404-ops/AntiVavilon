from commercial.slavic_matrix.artifact_issuer import ArtifactIssuer
from commercial.gateway.config import CONFIG
from commercial.gateway.order_manager import mark_paid, get_order_by_seal
from commercial.gateway.certificate_renderer import CertificateRenderer
import urllib.parse
import subprocess
import sys
import os

issuer = ArtifactIssuer()
renderer = CertificateRenderer()

def handle_commercial_message(text: str):
    """
    Возвращает (response_text, reply_markup, doc_path)
    """
    text = text.strip()

    # 1. Подтверждение оплаты
    if text.startswith("/confirm_") or text.startswith("/paid_"):
        seal = text.split("_", 1)[1].strip()
        if mark_paid(seal):
            cert = renderer.render(seal)
            try:
                ord_info = get_order_by_seal(seal)
                price_val = f"{int(ord_info['price'])} KZT" if ord_info and "price" in ord_info.keys() else "5000 KZT"
                ord_id = ord_info['id'] if ord_info and "id" in ord_info.keys() else seal[:8]
                full_seal = ord_info['seal'] if ord_info and "seal" in ord_info.keys() else seal
                tag_msg = f"INV-{ord_id} PAID {price_val} | hash {full_seal[:8]}..."
                script_path = os.path.expanduser("~/AntiVavilon/scripts/push_shift_report.py")
                subprocess.Popen([sys.executable, script_path, tag_msg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
            res_msg = (
                "✅ *ОПЛАТА ПОДТВЕРЖДЕНА (5000 KZT)*\n"
                f"Пломба: `{seal[:16]}...`\n"
                "Артефакт зафиксирован в казне узла."
            )
            return (res_msg, None, str(cert))
        return ("❌ Пломба не найдена в WAL.", None, None)

    # 2. Если пришло имя (одно слово или русские буквы)
    clean_name = text.split()[0].capitalize()
    order = issuer.issue_passport(clean_name, 5000)
    seal = order["seal"]
    short_seal = seal[:16]
    analysis = order["analysis"]

    kaspi_comment = urllib.parse.quote(f"A18-{short_seal[:8]}")
    kaspi_url = f"https://kaspi.kz/pay/{CONFIG.kaspi_phone}?amount=5000&comment={kaspi_comment}"

    msg = (
        "⚡️ *СУВЕРЕННЫЙ ПАСПОРТ ИМЕНИ (0+0=1)*\n\n"
        f"👤 Владелец: *{clean_name}*\n"
        f"• Буквица: `{analysis['bukvy_chain']}`\n"
        f"• Мера: *{analysis['slavic_measure']}*\n"
        f"• Коло (корень): *{analysis['root_value']}*\n\n"
        f"🔐 Пломба SHA-256: `{short_seal}...`\n"
        "Статус: `ISSUED_UNPAID`\n\n"
        "Для закрепления вечного сертификата и выдачи SVG-артефакта:"
    )

    markup = {
        "inline_keyboard": [
            [{"text": "💳 Оплатить 5 000 KZT в Kaspi", "url": kaspi_url}],
            [{"text": "✅ Подтвердить оплату", "callback_data": f"confirm_{short_seal}"}]
        ]
    }

    return (msg, markup, None)
