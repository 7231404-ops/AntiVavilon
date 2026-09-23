#!/usr/bin/env python3
import sqlite3
import time
import json
import requests
from datetime import datetime

DB_PATH = "/data/data/com.termux/files/home/AntiVavilon/tubeteika_admin.db"
BOT_TOKEN = "***REMOVED_A18_OLD_1***"
ADMIN_CHAT_ID = "YOUR_ADMIN_CHAT_ID"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admin_actions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        action TEXT NOT NULL,
        details TEXT,
        result TEXT,
        duration REAL DEFAULT 0.0,
        error_message TEXT DEFAULT NULL
    )
    """)
    conn.commit()
    conn.close()

def get_analytics_data():
    """Сбор статистики: ТОП-3 команд, ошибки и последние перезапуски"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. ТОП-3 команды за сутки
    top_query = """
    SELECT action, COUNT(*) as cnt, AVG(duration) as avg_dur
    FROM admin_actions
    WHERE date(timestamp) = date('now')
    GROUP BY action
    ORDER BY cnt DESC
    LIMIT 3;
    """
    cursor.execute(top_query)
    top_actions = cursor.fetchall()
    
    # 2. Ошибки за сутки
    err_query = """
    SELECT COUNT(*) FROM admin_actions 
    WHERE result='error' AND date(timestamp) = date('now');
    """
    cursor.execute(err_query)
    errors_cnt = cursor.fetchone()[0]
    
    # 3. Последние 5 перезапусков стека
    restarts_query = """
    SELECT timestamp FROM admin_actions
    WHERE action='restart_stack'
    ORDER BY timestamp DESC
    LIMIT 5;
    """
    cursor.execute(restarts_query)
    restarts = cursor.fetchall()
    
    # 4. Почасовая активность (для Chart.js)
    hourly_query = """
    SELECT strftime('%H', timestamp) as hour, COUNT(*) 
    FROM admin_actions 
    WHERE date(timestamp) = date('now')
    GROUP BY hour;
    """
    cursor.execute(hourly_query)
    hourly_stats = dict(cursor.fetchall())
    
    conn.close()
    return top_actions, errors_cnt, restarts, hourly_stats

def send_daily_report():
    top_actions, errors_cnt, restarts, _ = get_analytics_data()
    today_str = datetime.now().strftime("%d.%m.%Y")
    
    report = f"📊 <b>Админ-дайджест и Аутсорсинг {today_str}</b>\n\n"
    
    # Секция ТОП-команд
    if top_actions:
        report += "🏆 <b>ТОП-3 команды за сутки:</b>\n"
        for idx, (action, count, avg_dur) in enumerate(top_actions, 1):
            avg_dur_str = f"{avg_dur:.2f}с" if avg_dur else "0s"
            report += f"{idx}. <code>{action}</code> — {count} раз (ср. отклик: {avg_dur_str})\n"
    else:
        report += "ℹ️ Активных команд за сегодня не зафиксировано.\n"
        
    # Секция ошибок
    report += f"\n⚠️ Ошибок/Сбоев за сутки: <b>{errors_cnt}</b>\n"
    
    # Секция перезапусков
    if restarts:
        report += "\n🔄 <b>Последние перезапуски стека:</b>\n"
        for (ts,) in restarts:
            report += f"• <code>{ts}</code>\n"
    else:
        report += "✅ Перезапусков стека за сутки не требовалось.\n"

    if BOT_TOKEN != "***REMOVED_A18_OLD_1***":
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {"chat_id": ADMIN_CHAT_ID, "text": report, "parse_mode": "HTML"}
        try:
            requests.post(url, json=payload, timeout=10)
            print("✅ Расширенный дайджест успешно отправлен в Telegram.")
        except Exception as e:
            print(f"❌ Ошибка отправки: {e}")
    else:
        print("💡 Тестовый прогон отчёта:\n")
        print(report)

if __name__ == "__main__":
    init_db()
    send_daily_report()
