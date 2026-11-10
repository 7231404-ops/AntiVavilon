#!/usr/bin/env python3
import os, sys, sqlite3, datetime, requests, subprocess, time

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
DB_PATH = os.path.expanduser("~/AntiVavilon/data/knowledge_base.db")
SCRIPT_RENDER = os.path.expanduser("~/AntiVavilon/scripts/generate_composite.sh")
OUTPUT_VIDEO = os.path.expanduser("~/AntiVavilon/output/tch20_crt_production.mp4")
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

def send_message(chat_id, text):
    try:
        requests.post(f"{API_URL}/sendMessage", json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"}, timeout=10)
    except Exception as e:
        print(f"[-] Send error: {e}")

def send_document(chat_id, filepath, caption=""):
    try:
        with open(filepath, "rb") as f:
            requests.post(f"{API_URL}/sendDocument", files={"document": f}, data={"chat_id": chat_id, "caption": caption}, timeout=30)
    except Exception as e:
        print(f"[-] Send doc error: {e}")

def send_video(chat_id, filepath, caption=""):
    try:
        with open(filepath, "rb") as f:
            requests.post(f"{API_URL}/sendVideo", files={"video": f}, data={"chat_id": chat_id, "caption": caption}, timeout=60)
    except Exception as e:
        print(f"[-] Send video error: {e}")

def get_node_status():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    uptime = subprocess.getoutput("uptime -p")
    db_size = os.path.getsize(DB_PATH) // 1024 if os.path.exists(DB_PATH) else 0
    return (
        f"<b>🛡 Узел TCH-20 (AntiVavilon) — Статус</b>\n\n"
        f"⏱ <b>Время:</b> {now}\n"
        f"⚡️ <b>Uptime:</b> {uptime}\n"
        f"💾 <b>Размер базы:</b> {db_size} KB\n"
        f"📡 <b>Вещание 432 Гц:</b> Активно\n"
        f"🎬 <b>Видео-композитинг:</b> Готов"
    )

def get_db_stats():
    if not os.path.exists(DB_PATH): return "База данных не найдена."
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM ktz_incidents;")
        total = cur.fetchone()[0]
        cur.execute("SELECT event_category, COUNT(*) FROM ktz_incidents GROUP BY event_category;")
        rows = cur.fetchall()
        conn.close()
        res = f"<b>📊 Статистика базы ҚТЖ</b>\nВсего: <code>{total}</code>\n\n"
        for cat, cnt in rows:
            res += f"• {cat}: <b>{cnt}</b>\n"
        return res
    except Exception as e:
        return f"Ошибка БД: {e}"

def search_incidents(query):
    if not os.path.exists(DB_PATH): return "База данных не найдена."
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        sql = '''
            SELECT i.id, i.incident_date, i.event_category, i.rolling_stock, i.root_cause
            FROM ktz_incidents i
            JOIN ktz_incidents_fts f ON f.rowid = i.id
            WHERE ktz_incidents_fts MATCH ?
            ORDER BY i.incident_date DESC LIMIT 5;
        '''
        cur.execute(sql, (query,))
        rows = cur.fetchall()
        conn.close()
        if not rows: return f"По запросу <code>{query}</code> ничего не найдено."
        out = f"<b>🔍 Результаты поиска ({query}):</b>\n\n"
        for r in rows:
            out += f"<b>#{r[0]} | {r[1]}</b>\n⚠️ <i>{r[2]}</i>\n🚂 {r[3]}\n📌 <b>Причина:</b> {r[4]}\nДля видео: <code>/render {r[0]}</code>\n-------------------------\n"
        return out
    except Exception as e:
        return f"Ошибка FTS5: {e}"

def render_incident_video(chat_id, incident_id):
    if not os.path.exists(DB_PATH):
        send_message(chat_id, "База данных не найдена.")
        return
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT id, incident_date, event_category, rolling_stock, root_cause FROM ktz_incidents WHERE id = ?;", (incident_id,))
        row = cur.fetchone()
        conn.close()
        if not row:
            send_message(chat_id, f"Инцидент #{incident_id} не найден.")
            return

        send_message(chat_id, f"🎬 Начинаю рендер видео для инцидента #{row[0]} ({row[2]})... Ожидайте ~5-7 сек.")
        
        title = f"{row[2]} ({row[3]})"
        cause = f"Причина: {row[4][:60]}..."
        
        res = subprocess.run([SCRIPT_RENDER, title, cause], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if "ERROR" not in res.stdout and os.path.exists(OUTPUT_VIDEO):
            caption = f"🛡 <b>TCH-20 Аналитический отчёт</b>\n\n<b>Инцидент #{row[0]}</b>\n⚠️ {row[2]}\n🚂 {row[3]}\n📅 {row[1]}\n📌 <b>Коренная причина:</b> {row[4]}"
            send_video(chat_id, OUTPUT_VIDEO, caption=caption)
        else:
            send_message(chat_id, f"Ошибка при рендеринге: {res.stderr}")
    except Exception as e:
        send_message(chat_id, f"Сбой процесса рендера: {e}")

def handle_update(upd):
    msg = upd.get("message", {})
    text = msg.get("text", "").strip()
    chat_id = msg.get("chat", {}).get("id")
    if not text or not chat_id: return

    if text in ["/start", "/help"]:
        send_message(chat_id, "<b>🎮 Пульт TCH-20</b>\n\n/status — Мониторинг\n/stats — Статистика БД\n/find <i>слово</i> — Поиск инцидента\n/render <i>id</i> — Собрать видео-отчёт\n/backup — Скачать базу")
    elif text.startswith("/status"):
        send_message(chat_id, get_node_status())
    elif text.startswith("/stats"):
        send_message(chat_id, get_db_stats())
    elif text.startswith("/backup"):
        if os.path.exists(DB_PATH):
            send_document(chat_id, DB_PATH, caption="📦 Резервная копия базы знаний")
        else:
            send_message(chat_id, "База не найдена.")
    elif text.startswith("/render"):
        parts = text.split()
        if len(parts) > 1 and parts[1].isdigit():
            render_incident_video(chat_id, int(parts[1]))
        else:
            send_message(chat_id, "Укажите ID: <code>/render 1</code>")
    elif text.startswith("/find"):
        parts = text.split(maxsplit=1)
        send_message(chat_id, search_incidents(parts[1]) if len(parts) > 1 else "Укажите запрос: <code>/find стрел*</code>")
    else:
        send_message(chat_id, search_incidents(f"{text}*"))

def main():
    if not BOT_TOKEN:
        print("[-] Экспортируйте TELEGRAM_BOT_TOKEN перед запуском.")
        return
    print("[+] Пульт управления TCH-20 запущен. Слушаю команды...")
    offset = 0
    while True:
        try:
            r = requests.get(f"{API_URL}/getUpdates?offset={offset}&timeout=20", timeout=25).json()
            if r.get("ok"):
                for upd in r.get("result", []):
                    offset = upd["update_id"] + 1
                    handle_update(upd)
        except Exception:
            time.sleep(3)

if __name__ == "__main__":
    main()
