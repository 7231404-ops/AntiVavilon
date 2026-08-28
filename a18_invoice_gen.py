#!/usr/bin/env python3
import datetime

def generate_invoice_text(lead_id: int, client_name: str, contact: str, tariff: str) -> str:
    """Генерация текста счета/оффера на монетизацию"""
    now = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    
    if "10 000" in tariff:
        amount = "10 000 ₸"
        desc = "Доступ к обучающему контуру и базам SQLite Академии A18"
    else:
        amount = "25 000 ₸"
        desc = "Технический аудит инфраструктуры, доступов и резервного копирования A18"
        
    invoice = (
        f"🧾 **СЧЕТ НА ОПЛАТУ № A18-{lead_id:04d}**\n"
        f"🗓 **Дата:** {now}\n"
        f"👤 **Плательщик:** {client_name} ({contact})\n"
        f"────────────────────────\n"
        f"📌 **Услуга:** {tariff}\n"
        f"📝 **Описание:** {desc}\n"
        f"💰 **К оплате:** `{amount}`\n"
        f"────────────────────────\n"
        f"🏦 **Реквизиты оплаты (Kaspi / Bank):**\n"
        f"`+7 700 000 00 00` (Сергей Петрович К.)\n"
        f"ℹ️ *В назначении платежа укажите: A18-{lead_id:04d}*"
    )
    return invoice

if __name__ == "__main__":
    print(generate_invoice_text(1, "Сергей Петрович", "@sp_admin", "🎓 Академия A18 (10 000 ₸)"))
