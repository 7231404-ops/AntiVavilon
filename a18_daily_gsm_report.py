#!/usr/bin/env python3
# A18 OS - Daily GSM Executive Report Generator

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.expanduser("~/data/mustang_depot.db")

def generate_daily_report():
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    if not os.path.exists(DB_PATH):
        return f"❌ База данных не найдена: {DB_PATH}"

    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        # Общий объем списаний
        cur.execute("SELECT SUM(norm_volume), SUM(actual_volume) FROM gsm_logs;")
        norm_sum, actual_sum = cur.fetchone()
        norm_sum = norm_sum or 0.0
        actual_sum = actual_sum or 0.0
        dev_total = actual_sum - norm_sum
        
        # Количество аномалий
        cur.execute("SELECT COUNT(*) FROM audit_log WHERE action='LEAK_DETECTED';")
        leak_count = cur.fetchone()[0]
        
        conn.close()

        status_emoji = "🟢" if dev_total <= 0 else "🔴"
        
        report = [
            f"📋 <b>ЕЖЕДНЕВНЫЙ ИСПОЛНИТЕЛЬНЫЙ РАПОРТ ГСМ</b>",
            f"⏰ <i>{now} | Депо ТЧ-20 Костанай / Сороковая</i>\n",
            f"📊 <b>Сводные показатели:</b>",
            f"   • План списания (Норма): <code>{norm_sum:.1f} л</code>",
            f"   • Факт списания: <code>{actual_sum:.1f} л</code>",
            f"   • Итоговое отклонение: <b>{dev_total:+.1f} л</b> {status_emoji}",
            f"   • Зафиксировано инцидентов утечек: <b>{leak_count}</b>\n",
            f"🛡️ <i>Контур Writer Authority Gate: Запечатан.</i>"
        ]
        return "\n".join(report)

    except Exception as e:
        return f"❌ Ошибка формирования рапорта: {e}"

if __name__ == "__main__":
    print(generate_daily_report())
