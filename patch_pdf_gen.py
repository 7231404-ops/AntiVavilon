import os

bot_path = os.path.expanduser('~/AntiVavilon/a18_admin_bot.py')

with open(bot_path, 'r', encoding='utf-8') as f:
    content = f.read()

pdf_code = '''
# ==========================================
# REAL PDF GENERATOR MODULE (A18)
# ==========================================
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_a18_invoice_pdf(filename, supplier_bin, client_bin, details):
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 750, "СЧЕТ НА ОПЛАТУ (A18 SYSTEMS)")
    c.setFont("Helvetica", 12)
    c.drawString(100, 720, f"Поставщик (БИН/ИИН): {supplier_bin}")
    c.drawString(100, 700, f"Покупатель (БИН/ИИН): {client_bin}")
    c.drawString(100, 680, f"Назначение и сумма: {details}")
    c.drawString(100, 640, "Статус: Сформировано через A18 Autonomous Agent")
    c.save()

@bot.message_handler(func=lambda m: m.text and len(m.text.splitlines()) >= 2 and any(char.isdigit() for char in m.text))
def handle_lead_data_real_pdf(message):
    bot.reply_to(message, "Формирую официальный PDF-счет... 10 сек.")
    lines = message.text.splitlines()
    sup = lines[0] if len(lines) > 0 else "Н/Д"
    cli = lines[1] if len(lines) > 1 else "Н/Д"
    det = " ".join(lines[2:]) if len(lines) > 2 else "Услуги"
    
    pdf_file = f"/tmp/invoice_{message.chat.id}.pdf"
    try:
        create_a18_invoice_pdf(pdf_file, sup, cli, det)
        with open(pdf_file, 'rb') as doc:
            bot.send_document(message.chat.id, doc, caption=(
                "Готово! Вот твой сформированный счет [PDF].\\n\\n"
                "Проверь — все верно?\\n\\n"
                "Если сэкономит тебе 30-40 мин, запиши мне голосовое на 5 сек: «сколько времени сэкономил». "
                "Поставлю как кейс и для тебя дальше все счета будут по 1 клику."
            ))
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка при сборке PDF: {e}")
'''

if 'create_a18_invoice_pdf' not in content:
    with open(bot_path, 'a', encoding='utf-8') as f:
        f.write(pdf_code)
    print("✅ Реальная генерация PDF внедрена в a18_admin_bot.py!")
else:
    print("ℹ️ Модуль PDF уже встроен.")
