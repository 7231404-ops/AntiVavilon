import os
import json
import sqlite3
import urllib.request
import datetime

BASE_DIR = os.path.expanduser('~/AntiVavilon')
DB_PATH = os.path.join(BASE_DIR, 'mustang_depot.db')
LOG_PATH = os.path.expanduser('~/cloudflared.log')
TOKEN = "***REMOVED_A18_OLD_1***"
ADMIN_ID = "1853566764"
STATS_URL = "http://127.0.0.1:8767/stats"

def send_msg(chat_id, text):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data=json.dumps(payload).encode('utf-8'),
        headers={"Content-Type": "application/json"}
    )
    urllib.request.urlopen(req, timeout=5)

def get_stats():
    try:
        req = urllib.request.urlopen(STATS_URL, timeout=2)
        data = json.loads(req.read().decode())
        return data.get("active_listeners", 0), data.get("track", "Синхронизация..."), data.get("period", "day")
    except Exception:
        return 0, "Оффлайн", "error"

def get_current_url():
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, 'r', errors='ignore') as f:
                for line in reversed(f.readlines()):
                    if 'trycloudflare.com' in line:
                        for word in line.split():
                            if 'trycloudflare.com' in word and word.startswith('http'):
                                return word.strip()
        except Exception:
            pass
    return "http://127.0.0.1:8888"

def get_db_metrics():
    top_tracks = []
    daily_income = 0
    total_vip = 0
    
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            
            # Топ-3 трека за 24 часа
            cur.execute("""
                SELECT track_name, COUNT(*) as cnt 
                FROM radio_analytics 
                WHERE timestamp >= datetime('now', '-1 day', 'localtime')
                GROUP BY track_name 
                ORDER BY cnt DESC 
                LIMIT 3
            """)
            top_tracks = cur.fetchall()
            
            # Доход за сегодня
            today = datetime.date.today().isoformat()
            cur.execute("""
                SELECT SUM(amount) 
                FROM cash_transactions 
                WHERE date(timestamp) = ?
            """, (today,))
            res = cur.fetchone()[0]
            daily_income = res if res is not None else 0
            
            # Всего VIP-доступов
            cur.execute("SELECT COUNT(*) FROM vip_activations")
            total_vip = cur.fetchone()[0]
            
            conn.close()
        except Exception:
            pass
            
    return top_tracks, daily_income, total_vip

listeners, track, period = get_stats()
top_tracks, daily_income, total_vip = get_db_metrics()
public_url = get_current_url()

period_ru = {"morning": "Утро", "day": "День", "evening": "Вечер", "night": "Ночь"}.get(period, "Авто")

top_text = ""
if top_tracks:
    top_text = "\n\n<b>🔥 Топ-3 ротаций (24ч):</b>\n" + "\n".join([f" • {t[0]} — {t[1]} раз" for t in top_tracks])

msg = f"""📊 <b>ЭФИРНЫЙ ПУЛЬС РАДИО-102</b>
<i>{datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}</i>

<b>📡 Слушателей онлайн:</b> {listeners} чел.
<b>🎵 Сейчас в эфире:</b> <code>{track}</code>
<b>⏰ Режим ротации:</b> {period_ru}{top_text}

<b>💳 Кассовый узел (Kaspi 20 000 ₸):</b>
 • Доход за сегодня: <b>{daily_income:,} ₸</b>
 • Активных VIP-ключей: <b>{total_vip}</b>

🌐 <b>Витрина:</b> <a href="{public_url}">{public_url}</a>
"""

send_msg(ADMIN_ID, msg)
