import os
from datetime import datetime
from a18_payment_gate import BANK_DETAILS

DOCS_DIR = os.path.expanduser("~/AntiVavilon/docs/commercial")
os.makedirs(DOCS_DIR, exist_ok=True)

PROPOSALS = [
    {
        "filename": "PROPOSAL_KTZ_TCHE20.html",
        "client": "АО «НК «Қазақстан темір жолы» (ТЧЭ-20 Костанай)",
        "subject": "Внедрение суверенного RAG-Оракула для верификации регламентов ТО-1 локомотивов",
        "basis": "Постановление Правительства РК №370 от 26.05.2025 и поручения АО «Самрук-Қазына»",
        "price": "350 000 ₸",
        "roi_text": "Снижение нагрузки на ревизорский аппарат на 40%, устранение риска ошибок в толковании Приказа №540-ЦЗ, детерминированная проверка нормативов за 0.04 сек с фиксацией SHA-256 доказательств."
    },
    {
        "filename": "PROPOSAL_SARYARKA_AUTOPLANT.html",
        "client": "ТОО «СарыаркаАвтоПром» (Отдел сбыта и клиентского сервиса)",
        "subject": "Подключение автономного WhatsApp/Telegram ИИ-шлюза для автосалонов и сервиса",
        "basis": "Оптимизация воронки продаж и ускорение обработки входящих заявок из мессенджеров",
        "price": "150 000 ₸",
        "roi_text": "Мгновенный ответ клиентам за 1.5 сек в режиме 24/7, ликвидация потерь до 35% ночных и праздничных заявок, прямая интеграция в 1С/CRM без ежемесячных платежей сторонним облачным сервисам."
    },
    {
        "filename": "PROPOSAL_KOSTANAY_MELKOMBINAT.html",
        "client": "ТОО «Костанайский Мелькомбинат» (Служба логистики и автопарка)",
        "subject": "Автоматизация учёта путевых листов и контроля списания ГСМ автотранспорта",
        "basis": "Ликвидация скрытых потерь топлива и перевод документооборота в цифровой реестр",
        "price": "120 000 ₸",
        "roi_text": "Экономия до 8–12% на расходе дизельного топлива, автоматическое формирование юридических актов учета в SQLite, полная прозрачность остатков в режиме реального времени."
    }
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <title>{subject}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f111a; color: #e0e6ed; margin: 0; padding: 30px 15px; }}
        .doc {{ max-width: 720px; margin: auto; background: #181b29; border: 1px solid #2d334d; border-radius: 16px; padding: 40px; box-shadow: 0 15px 40px rgba(0,0,0,0.6); }}
        .header {{ border-bottom: 2px solid #3d466b; padding-bottom: 20px; margin-bottom: 25px; display: flex; justify-content: space-between; align-items: flex-start; }}
        .brand {{ font-size: 22px; font-weight: 900; color: #64b5f6; letter-spacing: 1px; }}
        .brand span {{ color: #00e676; }}
        .date {{ font-size: 13px; color: #90a4ae; }}
        .client-box {{ background: #202538; border-left: 4px solid #64b5f6; padding: 15px; border-radius: 8px; margin-bottom: 25px; }}
        .title {{ font-size: 20px; font-weight: bold; color: #ffffff; margin-bottom: 15px; line-height: 1.4; }}
        .section {{ margin: 25px 0; }}
        .section-title {{ font-size: 14px; font-weight: bold; color: #80d8ff; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 10px; }}
        .text {{ font-size: 14px; line-height: 1.6; color: #cfd8dc; }}
        .roi-box {{ background: #1b2e28; border: 1px solid #2e7d32; border-radius: 10px; padding: 18px; margin: 20px 0; }}
        .roi-title {{ font-weight: bold; color: #00e676; font-size: 15px; margin-bottom: 6px; }}
        .price-box {{ background: #2b211b; border: 1px solid #ff8f00; border-radius: 10px; padding: 18px; display: flex; justify-content: space-between; align-items: center; margin: 25px 0; }}
        .price-val {{ font-size: 24px; font-weight: bold; color: #ffb74d; }}
        .bank-details {{ background: #131522; border-radius: 10px; padding: 20px; font-size: 13px; color: #b0bec5; border: 1px solid #262b42; }}
        .bank-details b {{ color: #ffffff; }}
        .footer {{ margin-top: 35px; border-top: 1px solid #2d334d; padding-top: 20px; display: flex; justify-content: space-between; font-size: 13px; color: #90a4ae; }}
        @media print {{ body {{ background: #fff; color: #000; }} .doc {{ background: #fff; color: #000; border: none; box-shadow: none; padding: 0; }} }}
    </style>
</head>
<body>
    <div class="doc">
        <div class="header">
            <div>
                <div class="brand">A18 <span>SYSTEMS</span></div>
                <div style="font-size:12px; color:#90a4ae; margin-top:3px;">Суверенные ИИ-решения и автоматизация • г. Костанай</div>
            </div>
            <div class="date">Дата: {date}</div>
        </div>

        <div class="client-box">
            <div style="font-size:12px; color:#90a4ae;">Заказчик:</div>
            <div style="font-size:16px; font-weight:bold; color:#fff; margin-top:3px;">{client}</div>
        </div>

        <div class="title">{subject}</div>

        <div class="section">
            <div class="section-title">1. Нормативное основание и назначение:</div>
            <div class="text">{basis}</div>
        </div>

        <div class="roi-box">
            <div class="roi-title">📈 Экономический эффект и преимущества (ROI):</div>
            <div class="text">{roi_text}</div>
        </div>

        <div class="price-box">
            <div>
                <div style="font-size:13px; color:#ffb74d; font-weight:bold;">Стоимость внедрения пилота (30 дней):</div>
                <div style="font-size:12px; color:#cfd8dc;">Включает развертывание, настройку и гарантийную поддержку</div>
            </div>
            <div class="price-val">{price}</div>
        </div>

        <div class="section">
            <div class="section-title">2. Официальные реквизиты для взаиморасчетов:</div>
            <div class="bank-details">
                • <b>Получатель:</b> {beneficiary}<br>
                • <b>ИИН:</b> {iin}<br>
                • <b>Банк получателя:</b> {bank} (БИК: {bic})<br>
                • <b>Расчетный счет (IBAN):</b> <code>{iban}</code><br>
                • <b>Контакты разработчика:</b> sergey@a18.systems | г. Костанай
            </div>
        </div>

        <div class="footer">
            <div>Разработчик: <b>Давыдов Сергей Петрович</b></div>
            <div>Статус: <b>ГОТОВО К ЗАКЛЮЧЕНИЮ ДОГОВОРА</b></div>
        </div>
    </div>
</body>
</html>
"""

def build_all_b2b_proposals():
    now_str = datetime.now().strftime("%d.%m.%Y")
    print("\n📑 [B2B Proposal Builder] Генерация официальных коммерческих предложений...")
    
    for p in PROPOSALS:
        out_path = os.path.join(DOCS_DIR, p["filename"])
        html = HTML_TEMPLATE.format(
            subject=p["subject"],
            client=p["client"],
            basis=p["basis"],
            roi_text=p["roi_text"],
            price=p["price"],
            date=now_str,
            beneficiary=BANK_DETAILS["beneficiary"],
            iin=BANK_DETAILS["iin"],
            bank=BANK_DETAILS["bank"],
            bic=BANK_DETAILS["bic"],
            iban=BANK_DETAILS["iban"]
        )
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f" • Создано КП: {p['filename']} ({p['client'][:30]}...)")
        
    print(f"\n✅ Все 3 коммерческих предложения готовы в папке docs/commercial/!\n")

if __name__ == "__main__":
    build_all_b2b_proposals()
