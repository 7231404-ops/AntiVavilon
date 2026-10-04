import sqlite3
import html
from pathlib import Path

DB_PATH = Path.home() / "AntiVavilon" / "antivavilon.db"

def get_leads_report():
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT id, tg_id, username, full_name, created_at, status FROM mentorship_applications ORDER BY id DESC LIMIT 15;")
        rows = cur.fetchall()
        conn.close()

        if not rows:
            return "ℹ️ <b>Заявок на наставничество пока нет.</b>"

        lines = [
            "🎓 <b>РЕЕСТР ЗАЯВОК НА НАСТАВНИЧЕСТВО (TCH-20):</b>",
            "────────────────────────"
        ]
        for r in rows:
            uname = f"@{r[2]}" if r[2] else "нет username"
            clean_id = str(r[1]).replace("'", "")
            lines.append(f"#{r[0]} | <b>{html.escape(str(r[3]))}</b> ({uname})")
            lines.append(f"ID: <code>{clean_id}</code> | {r[4]} | <b>{r[5]}</b>\n")
        
        lines.append("────────────────────────")
        lines.append("📍 <i>Лимит потока: 10 мест | Старт: 06 дек 2026</i>")
        return "\n".join(lines)
    except Exception as e:
        return f"⚠️ Ошибка чтения БД: {e}"
