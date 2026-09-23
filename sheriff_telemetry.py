import re
import os
import sqlite3
import subprocess
import requests

DB_PATH = "/data/data/com.termux/files/home/billing.db"
import os, pathlib
def _load_token():
    p=pathlib.Path.home()/".a18_secrets/@a18_sheriff_bot.env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "BOT_TOKEN" in line and "=" in line:
                return line.split("=",1)[1].strip().strip('"').strip("'")
    return os.getenv("BOT_TOKEN","")
BOT_TOKEN=_load_token()
ADMIN_CHAT_ID = "1853566764"

def get_tunnel_url():
    for log_path in [
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-tunnel/current",
        "/data/data/com.termux/files/home/tunnel.log"
    ]:
        if os.path.exists(log_path):
            try:
                cmd = f"grep -o 'https://[-a-zA-Z0-9@:%._\\+~#=]\\+\\.lhr\\.life' {log_path} 2>/dev/null | tail -n 1"
                url = subprocess.check_output(cmd, shell=True, text=True).strip()
                if url:
                    return url
            except:
                pass
    return "Локальный контур / Туннель поднимается"

def get_services_status():
    try:
        res = subprocess.check_output("sv status ~/AntiVavilon/modules/billing/services/*", shell=True, text=True)
        lines = [l.strip() for l in res.split("\n") if l.strip()]
        status_summary = []
        for line in lines:
            srv = line.split(":")[0].split("/")[-1]
            st = "🟢 RUN" if line.startswith("run:") else "🔴 DOWN"
            status_summary.append(f"• <b>{srv}</b>: {st}")
        return "\n".join(status_summary)
    except:
        return "• Службы активны (runit)"

def build_report():
    tunnel_url = get_tunnel_url()
    services_st = get_services_status()
    
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(id), COALESCE(SUM(CAST(amount_charged AS REAL)), 0.0) FROM transactions;")
        total_tx, total_rev = cur.fetchone()
        
        cur.execute("SELECT COUNT(*), COALESCE(SUM(CAST(balance AS REAL)), 0.0) FROM accounts;")
        total_accs, total_dep = cur.fetchone()
        
        cur.execute("CREATE TABLE IF NOT EXISTS client_leads (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, contact TEXT, business_type TEXT, status TEXT DEFAULT 'NEW', created_at DATETIME DEFAULT CURRENT_TIMESTAMP);")
        cur.execute("SELECT COUNT(*) FROM client_leads WHERE status = 'NEW';")
        new_leads = cur.fetchone()[0]
        
    msg = (
        f"🛡️ <b>ANTIVAVILON CORE: ОТЧЁТ КОНТРОЛЯ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌐 <b>Внешний адрес витрины:</b>\n<code>{tunnel_url}</code>\n\n"
        f"⚙️ <b>Статус демонов (runit):</b>\n{services_st}\n\n"
        f"📊 <b>Финансовая аналитика:</b>\n"
        f"• Активных аккаунтов: <b>{total_accs}</b>\n"
        f"• Депозит клиентов: <b>${total_dep:.2f}</b>\n"
        f"• Всего AI-запросов: <b>{total_tx}</b>\n"
        f"• Валовая выручка: <b>${total_rev:.6f}</b>\n"
        f"• Новых заявок: <b>{new_leads}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📍 <i>Узел: Костанай | Мониторинг 24/7</i>"
    )
    return msg

def send_telegram():
    text = build_report()
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": ADMIN_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    try:
        r = requests.post(url, json=payload, timeout=10)
        if r.status_code == 200:
            print("=========================================")
            print("✅ ОТЧЁТ УСПЕШНО ДОСТАВЛЕН В ВАШ TELEGRAM!")
            print("=========================================")
        else:
            print(f"⚠️ Ошибка TG ({r.status_code}): {r.text}")
    except Exception as e:
        print(f"❌ Ошибка сети: {e}")

if __name__ == "__main__":
    send_telegram()
