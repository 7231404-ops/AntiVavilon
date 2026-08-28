import os, sys, re, sqlite3, requests, subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon')
DB_PATH = os.path.join(BASE_DIR, 'data', 'mustang_depot.db')

def process_voice_cmd(text, chat_id, bot_token):
    text_lower = text.lower()
    response = f"🎙 **Голосовой ввод верифицирован:**\n\"{text}\"\n\n"
    
    # Intent 1: Статус систем и эфира
    if any(w in text_lower for w in ["статус", "радио", "эфир", "сервер"]):
        radio_proc = subprocess.getoutput("pgrep -f real_radio_player")
        web_proc = subprocess.getoutput("pgrep -f web3d_server")
        response += f"⚙️ **Мониторинг A18 OS:**\n"
        response += f"• Радио-102: {'🟢 ONLINE (PID ' + radio_proc + ')' if radio_proc else '🔴 OFFLINE'}\n"
        response += f"• Web3D Server: {'🟢 ONLINE (PID ' + web_proc + ')' if web_proc else '🔴 OFFLINE'}\n"
        response += f"• Public Ingress: `https://a18.systems/app`"
        
    # Intent 2: Суверенная БД Mustang Depot
    elif any(w in text_lower for w in ["база", "клиент", "сделк", "депо"]):
        if os.path.exists(DB_PATH):
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            try:
                clients_cnt = cur.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
                deals_cnt = cur.execute("SELECT COUNT(*) FROM deals").fetchone()[0]
                response += f"📊 **Mustang Depot DB:**\n"
                response += f"• Клиентов в реестре: **{clients_cnt}**\n"
                response += f"• Активных сделок: **{deals_cnt}**"
            except Exception as e:
                response += f"⚠️ Ошибка выборки DB: {e}"
            conn.close()
        else:
            response += "❌ База `mustang_depot.db` недоступна."
            
    # Intent 3: Fallback & Evidence Registration
    else:
        response += "🧠 **Intent Engine:** Команда зафиксирована в реестре событий.\n"
        response += "💡 _Используйте ключевые слова: статус, радио, база, клиенты._"

    # Evidence Gate (Запись события)
    try:
        if os.path.exists(DB_PATH):
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS interface_events (id INTEGER PRIMARY KEY AUTOINCREMENT, type TEXT, payload TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)")
            cur.execute("INSERT INTO interface_events (type, payload) VALUES (?, ?)", ('VOICE_COMMAND', text))
            conn.commit()
            conn.close()
    except Exception:
        pass

    requests.post(
        f"https://api.telegram.org/bot{bot_token}/sendMessage",
        data={'chat_id': chat_id, 'text': response, 'parse_mode': 'Markdown'}
    )
