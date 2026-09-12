import os
import sqlite3
import hashlib
import json
import urllib.request
from datetime import datetime

BOT_TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "5725109693"
PDF_FILE = "A18_Compliance_Act_TCHE20.pdf"

# 1. Генерация прямого PDF-документа с помощью встроенного ReportLab
def create_pdf_document():
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors

    doc = SimpleDocTemplate(PDF_FILE, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Заголовок
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        alignment=1,
        spaceAfter=12
    )
    story.append(Paragraph("АКТ КОМПЛЕКСНОГО АУДИТА БЕЗОПАСНОСТИ И ДОКУМЕНТООБОРОТА", title_style))
    story.append(Paragraph("Филиал ТОО 'КТЖ-Грузовые перевозки' — 'Костанайское эксплуатационное локомотивное депо' (ТЧЭ-20)", styles['Normal']))
    story.append(Spacer(1, 12))

    # Таблица реальных выявленных замечаний и статусов их устранения
    data = [
        ["Объект / Нарушение", "Нормативный акт", "Ответственный", "Срок", "Статус A18"],
        ["Тепловоз ЧМЭ3-5269\nПросрочка ТО-2 (>144ч)", "Приказ № 160\nот 07.08.2026", "Дежурный Шевцов С.А.", "15.08.2026", "ОТЦЕПЛЕН\n(ПТОЛ Тобол)"],
        ["Пом. маш. Тулегенов М.\nПросрочен КИП (>1 года)", "Протокол ГП\nот 11.08.2026", "ТЧЭЗД Чигур М.В.", "14.08.2026", "БЛОКИРОВАН\nВ НАРЯД"],
        ["Дизельное помещение\nМазутная ветошь, масла", "Приказ ЦУО-175", "Машинист Магажанов", "13.08.2026", "УСТРАНЕНО"],
        ["Склад ТС Костанай\nБаланс ДТ: 4 282.987 тн", "Акт ФТОО 'КТЖ-ГП'", "Мастер Екзеков А.Б.", "Постоянно", "УЧТЕНО В БД"]
    ]

    t = Table(data, colWidths=[130, 100, 100, 70, 90])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1a365d')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 9),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTSIZE', (0,1), (-1,-1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 15))

    # Рассчитываем контрольный SHA-256 хэш документа
    raw_bytes = json.dumps(data, ensure_ascii=False).encode('utf-8')
    sha256_hash = hashlib.sha256(raw_bytes).hexdigest()

    story.append(Paragraph(f"<b>Цифровой штамп подлинности (SHA-256):</b> {sha256_hash}", styles['Normal']))
    story.append(Paragraph(f"<b>Дата формирования:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (A18.OS Local Engine)", styles['Normal']))

    doc.build(story)
    print(f"✅ Документ {PDF_FILE} сформирован!")
    return sha256_hash

# 2. Отправка PDF как полноценного файла-документа в Telegram через multipart/form-data
def send_pdf_to_telegram(filepath):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"

    with open(filepath, "rb") as f:
        file_content = f.read()

    body = []
    # Chat ID
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{CHAT_ID}\r\n".encode())
    # Caption
    caption = "📌 **Официальный Акт комплексного аудита ТЧЭ-20 Костанай**\nСформирован системой A18 COMPLIANCE OS. Файл запечатан SHA-256."
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode())
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"parse_mode\"\r\n\r\nMarkdown\r\n".encode())
    # Document
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{os.path.basename(filepath)}\"\r\nContent-Type: application/pdf\r\n\r\n".encode())
    body.append(file_content)
    body.append(b"\r\n")
    body.append(f"--{boundary}--\r\n".encode())

    payload = b"".join(body)
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})

    try:
        with urllib.request.urlopen(req) as response:
            print("🚀 Готовый PDF-документ успешно доставлен Ирине Владимировне!")
    except Exception as e:
        print(f"❌ Ошибка отправки документа: {e}")

if __name__ == "__main__":
    create_pdf_document()
    send_pdf_to_telegram(PDF_FILE)
