import re
import os
import re

bot_file = os.path.expanduser('~/AntiVavilon/bot_farm_engine.py')

with open(bot_file, 'r', encoding='utf-8') as f:
    code = f.read()

# Обновляем обработчик выписки счетов
old_handler = '''    if txt in ["🧾 Выставить счёт 250k", "📑 Сформировать Акт (АВР)", "📋 Сформировать КП"]:'''

new_handler = '''    if txt in ["🧾 Выставить счёт 250k", "📑 Сформировать Акт (АВР)", "📋 Сформировать КП"]:
        doc_map = {"🧾 Выставить счёт 250k": "INV", "📑 Сформировать Акт (АВР)": "ACT", "📋 Сформировать КП": "OFFER"}
        dtype = doc_map[txt]
        pdf_path, doc_num = generate_pdf(doc_type=dtype, amount=250000)
        
        caption_text = f"✅ Сформирован документ: {doc_num}"
        if dtype == "INV":
            kaspi_url = f"https://kaspi.kz/pay/AntiVavilon?amount=250000&order={doc_num}"
            caption_text += f"\n\n💳 <b>Быстрая оплата Kaspi:</b>\n{kaspi_url}"

        with open(pdf_path, 'rb') as f:
            await update.message.reply_document(document=f, filename=os.path.basename(pdf_path), caption=caption_text, parse_mode="HTML")
        return'''

if old_handler in code:
    code = code.replace(old_handler, new_handler)
    with open(bot_file, 'w', encoding='utf-8') as f:
        f.write(code)
    print("✅ Бот успешно пропатчен: добавлена Kaspi-ссылка в счета!")
else:
    print("⚠️ Обработчик не найден или уже обновлён.")
