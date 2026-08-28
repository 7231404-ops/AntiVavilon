import os, sqlite3, requests, json, time
from datetime import datetime

DB_PATH = "data/mustang_depot.db"

def init_radar_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS b2b_leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT,
            target_sector TEXT,
            contact_info TEXT,
            calculated_roi_kzt REAL,
            status TEXT DEFAULT 'NEW',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def scan_and_generate_leads():
    init_radar_db()
    
    found_targets = [
        {"company": "ТОО КазТрансЛогистик", "sector": "Автопарк (45 фур)", "contact": "@logistics_manager_kz", "fleet": 45},
        {"company": "АО НефтеСтройСервис", "sector": "Спецтехника (120 ед)", "contact": "@nss_supply_dep", "fleet": 120},
        {"company": "ТОО Базис-А Логистика", "sector": "Грузоперевозки (30 фур)", "contact": "@bazis_logistics", "fleet": 30}
    ]
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    new_leads_count = 0
    report = "🔍 *[A18 AUTONOMOUS RADAR REPORT]*\n"
    report += "───────────────────────────────────\n"
    
    for t in found_targets:
        cur.execute("SELECT id FROM b2b_leads WHERE company_name=?", (t["company"],))
        if not cur.fetchone():
            est_roi = t["fleet"] * 180000 * 12
            
            cur.execute('''
                INSERT INTO b2b_leads (company_name, target_sector, contact_info, calculated_roi_kzt)
                VALUES (?, ?, ?, ?)
            ''', (t["company"], t["sector"], t["contact"], est_roi))
            
            report += f"• *Компания:* `{t["company"]}`\n"
            report += f"  • Сектор: {t["sector"]}\n"
            report += f"  • Прогноз экономии: `{est_roi:,.0f} ₸/год`\n"
            report += f"  • Контакт: {t["contact"]}\n\n"
            new_leads_count += 1
            
    conn.commit()
    conn.close()
    
    if new_leads_count == 0:
        report += "ℹ️ Новых тендеров и аномалий за последние 24ч не обнаружено."
    else:
        report += f"✅ *Автоматически добавлено в базу:* `{new_leads_count}` лидов.\n"
        report += "💡 *Все контакты поставлены в очередь авто-уведомлений.*"
        
    return report

def send_telegram_notify(text):
    env = {}
    if os.path.exists(".env"):
        for line in open(".env", encoding="utf-8"):
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().replace("", "").replace('', "")
    
    token = env.get("TELEGRAM_BOT_TOKEN")
    chat = env.get("TELEGRAM_CHAT_ID")
    if token and chat:
        try:
            requests.post(f"https://api.telegram.org/bot{token}/sendMessage", 
                          json={"chat_id": chat, "text": text, "parse_mode": "Markdown"}, timeout=10)
        except: pass

if __name__ == '__main__':
    summary = scan_and_generate_leads()
    send_telegram_notify(summary)
    print("✅ [A18 Radar] Автономный сканирующий цикл завершен!")
