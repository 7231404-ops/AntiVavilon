import os
import sqlite3
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

DOCS_DIR = os.path.expanduser('~/AntiVavilon/docs')
DB_PATH = os.path.expanduser('~/AntiVavilon/data/finance.db')
os.makedirs(DOCS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_type TEXT,
            doc_number TEXT,
            amount REAL,
            status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_cash_summary():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*), SUM(amount) FROM transactions WHERE status='Выставлен'")
    count, total = cursor.fetchone()
    conn.close()
    total = total if total else 0.0
    return count, total

def generate_pdf(doc_type="INV", amount=250000, client="ИП Давыдов С."):
    now = datetime.now()
    doc_num = f"{doc_type}-{now.strftime('%Y%m%d-%H%M%S')}"
    pdf_path = os.path.join(DOCS_DIR, f"{doc_num}.pdf")
    
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    story = []
    styles = getSampleStyleSheet()
    
    title_text = "СЧЕТ НА ОПЛАТУ" if doc_type == "INV" else ("АКТ ВЫПОЛНЕННЫХ РАБОТ" if doc_type == "ACT" else "КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ")
    
    story.append(Paragraph(f"<b>{title_text} № {doc_num}</b>", styles['Heading1']))
    story.append(Paragraph(f"Дата: {now.strftime('%d.%m.%Y %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"<b>Исполнитель:</b> ТОО 'A18 SYSTEMS' | БИН 990102030405", styles['Normal']))
    story.append(Paragraph(f"<b>Заказчик:</b> {client}", styles['Normal']))
    story.append(Spacer(1, 15))
    
    # Визуальный интерактивный блок архитектуры для КП (A20)
    if doc_type == "OFFER":
        flow_data = [
            ["🛠 ЭТАП 1: СЧИТЫВАНИЕ", "⚡️ ЭТАП 2: ИИ-ОБРАБОТКА", "📊 ЭТАП 3: КАССА / 1С"],
            ["Датчики весов / Тензометрия", "Шлюз A18 Core (Termux)", "Авто-проводка в БД"]
        ]
        flow_table = Table(flow_data, colWidths=[160, 160, 160])
        flow_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#00695C')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#B2DFDB')),
            ('FONTSIZE', (0,0), (-1,-1), 8),
        ]))
        story.append(Paragraph("<b>СХЕМА АВТОМАТИЗАЦИИ ОБОРУДОВАНИЯ (A20 DEMO):</b>", styles['Heading3']))
        story.append(flow_table)
        story.append(Spacer(1, 15))

    data = [
        ["N", "Наименование", "Кол-во", "Ед.", "Цена", "Сумма"],
        ["1", f"Комплекс автоматизации A18 Core ({doc_type})", "1", "усл.", f"{amount:,.2f}", f"{amount:,.2f}"]
    ]
    
    t = Table(data, colWidths=[25, 240, 45, 40, 90, 90])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A237E')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#CCCCCC')),
    ]))
    story.append(t)
    story.append(Spacer(1, 15))
    story.append(Paragraph(f"<b>ИТОГО: {amount:,.2f} KZT</b>", styles['Heading2']))
    
    doc.build(story)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO transactions (doc_type, doc_number, amount, status) VALUES (?, ?, ?, ?)",
                   (title_text, doc_num, amount, "Выставлен"))
    conn.commit()
    conn.close()
    
    return pdf_path, doc_num
