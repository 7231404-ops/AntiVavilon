import re
import re
from pathlib import Path

bot_file = Path.home() / "AntiVavilon" / "a18_bot.py"
content = bot_file.read_text(encoding="utf-8")

old_func = """def get_finance():
    if not os.path.exists(DB_PATH):
        return "⚠️ База данных не найдена."
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*), SUM(CASE WHEN status='PAID_AND_VERIFIED' THEN 1 ELSE 0 END) FROM invoices")
        total, paid = cur.fetchone()
        cur.execute("SELECT invoice_num, amount, status FROM invoices ORDER BY id DESC LIMIT 3")
        last_invs = cur.fetchall()
        conn.close()
        
        rows = "\\n".join([f"• <code>{inv[0]}</code>: {inv[1]:,} ₸ | {inv[2]}" for inv in last_invs])
        return (
            f"💰 <b>[Реестр DocFlow / Kaspi]</b>\\n"
            f"• <b>Всего счетов:</b> {total or 0}\\n"
            f"• <b>Оплачено:</b> {paid or 0}\\n\\n"
            f"<b>Последние операции:</b>\\n{rows if rows else 'Нет операций'}"
        )
    except Exception as e:
        return f"Ошибка БД: {e}\""""

new_func = """def get_finance():
    if not os.path.exists(DB_PATH):
        return "⚠️ База данных не найдена."
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM invoices ORDER BY rowid DESC LIMIT 5")
        rows_data = cur.fetchall()
        
        cur.execute("SELECT COUNT(*) FROM invoices")
        total = cur.fetchone()[0]
        
        # Подсчет оплаченных
        cur.execute("SELECT COUNT(*) FROM invoices WHERE status LIKE '%PAID%' OR status LIKE '%VERIFIED%'")
        paid = cur.fetchone()[0]
        conn.close()
        
        items = []
        for r in rows_data:
            d = dict(r)
            inv_num = d.get('invoice_num') or d.get('invoice_id') or d.get('number') or 'INV'
            amt = d.get('amount') or d.get('total_amount') or d.get('sum') or d.get('price') or 0
            st = d.get('status', 'NEW')
            try:
                amt_str = f"{int(amt):,} ₸"
            except:
                amt_str = f"{amt} ₸"
            items.append(f"• <code>{inv_num}</code>: {amt_str} | {st}")
            
        rows_str = "\\n".join(items) if items else "Нет операций"
        return (
            f"💰 <b>[Реестр DocFlow / Kaspi]</b>\\n"
            f"• <b>Всего счетов:</b> {total}\\n"
            f"• <b>Оплачено:</b> {paid}\\n\\n"
            f"<b>Последние операции:</b>\\n{rows_str}"
        )
    except Exception as e:
        return f"Ошибка БД: {e}\""""

if old_func in content:
    content = content.replace(old_func, new_func)
    bot_file.write_text(content, encoding="utf-8")
    print("[OK] Функция get_finance() успешно обновлена на универсальную.")
else:
    print("[!] Шаблон функции отличается, пересохраните a18_bot.py.")
