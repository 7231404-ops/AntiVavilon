import os
import sqlite3
import urllib.parse
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_PATH = os.path.join(BASE_DIR, "a18_docflow.db")
INVOICES_DIR = os.path.join(BASE_DIR, "docs/invoices")
os.makedirs(INVOICES_DIR, exist_ok=True)

BANK_DETAILS = {
    "beneficiary": "Давыдов Сергей Петрович",
    "iin": "680123350263",
    "bank": "АО «Kaspi Bank»",
    "bic": "CASPKZKA",
    "iban": "KZ35722C000102228506",
    "city": "г. Костанай, Республика Казахстан"
}

def generate_invoice_document(inv_num: str, counterparty: str, amount_kzt: int, purpose: str) -> str:
    now_str = datetime.now().strftime("%d.%m.%Y %H:%M")
    
    # Kaspi Pay ссылка / QR payload для перевода по реквизитам
    kaspi_qr_data = f"https://kaspi.kz/pay?iban={BANK_DETAILS['iban']}&iin={BANK_DETAILS['iin']}&amount={amount_kzt}&desc={urllib.parse.quote(inv_num)}"
    
    # Генерация HTML-счета для печати или отправки клиенту
    html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <title>Счет на оплату {inv_num}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; padding: 20px; }}
        .sheet {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 12px; max-width: 680px; margin: auto; padding: 30px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); }}
        .header {{ display: flex; justify-content: space-between; border-bottom: 2px solid #0284c7; padding-bottom: 15px; margin-bottom: 20px; }}
        .logo {{ font-size: 24px; font-weight: 900; color: #0284c7; letter-spacing: 1px; }}
        .badge {{ background: #e0f2fe; color: #0369a1; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: bold; height: fit-content; }}
        .details-table {{ width: 100%; border-collapse: collapse; margin: 15px 0 25px; }}
        .details-table td {{ padding: 8px 10px; border-bottom: 1px solid #f1f5f9; font-size: 13px; }}
        .details-table td:first-child {{ color: #64748b; width: 35%; font-weight: 500; }}
        .total-box {{ background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 8px; padding: 15px; text-align: right; margin-bottom: 25px; }}
        .total-label {{ font-size: 13px; color: #166534; font-weight: bold; }}
        .total-sum {{ font-size: 28px; color: #15803d; font-weight: 900; }}
        .qr-box {{ border: 2px dashed #94a3b8; border-radius: 12px; padding: 15px; text-align: center; background: #f8fafc; }}
        .qr-desc {{ font-size: 12px; color: #475569; margin-top: 8px; }}
        .footer {{ font-size: 11px; color: #94a3b8; text-align: center; margin-top: 25px; }}
    </style>
</head>
<body>
    <div class="sheet">
        <div class="header">
            <div>
                <div class="logo">A18 SYSTEMS</div>
                <div style="font-size: 12px; color: #64748b;">Суверенная цифровая инфраструктура</div>
            </div>
            <div class="badge">ОФИЦИАЛЬНЫЙ СЧЁТ</div>
        </div>

        <div style="font-size: 18px; font-weight: bold; margin-bottom: 15px;">Счёт на оплату № {inv_num} от {now_str}</div>

        <table class="details-table">
            <tr><td>Получатель:</td><td><b>{BANK_DETAILS['beneficiary']}</b></td></tr>
            <tr><td>ИИН:</td><td><code>{BANK_DETAILS['iin']}</code></td></tr>
            <tr><td>Банк получателя:</td><td>{BANK_DETAILS['bank']} (БИК: {BANK_DETAILS['bic']})</td></tr>
            <tr><td>IBAN счёт:</td><td><b style="color: #0369a1;">{BANK_DETAILS['iban']}</b></td></tr>
            <tr><td>Плательщик:</td><td><b>{counterparty}</b></td></tr>
            <tr><td>Назначение платежа:</td><td>{purpose}</td></tr>
        </table>

        <div class="total-box">
            <div class="total-label">ИТОГО К ОПЛАТЕ:</div>
            <div class="total-sum">{amount_kzt:,} ₸</div>
        </div>

        <div class="qr-box">
            <div style="font-weight: bold; font-size: 13px; color: #1e293b;">⚡ ОПЛАТА ЧЕРЕЗ KASPI BANK</div>
            <div class="qr-desc">Перевод по номеру счета IBAN <b>{BANK_DETAILS['iban']}</b> в приложении Kaspi.kz</div>
        </div>

        <div class="footer">
            Документ сформирован системой AntiVavilon OS • {BANK_DETAILS['city']}
        </div>
    </div>
</body>
</html>"""
    
    file_path = os.path.join(INVOICES_DIR, f"{inv_num}.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    return file_path

if __name__ == "__main__":
    test_file = generate_invoice_document("A18-INV-DEMO-01", "ТОО «СарыаркаАвтоПром»", 250000, "Подключение CRM-шлюза A18")
    print(f"✅ Документ счета сгенерирован: {test_file}")
