#!/usr/bin/env python3
# A18 OS - Cost Leakage Finder (Real SQLite Audit)

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.expanduser("~/data/mustang_depot.db")

def analyze_leaks():
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    if not os.path.exists(DB_PATH):
        return f"❌ База данных не найдена по пути: {DB_PATH}"

    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        # НАСТОЯЩИЙ SQL-ЗАПРОС ПОИСКА ПЕРЕРАСХОДОВ
        query = """
        SELECT transaction_id, depot, item_name, norm_volume, actual_volume, 
               (actual_volume - norm_volume) AS deviation,
               ROUND(((actual_volume - norm_volume) / norm_volume) * 100, 1) AS dev_pct
        FROM gsm_logs
        WHERE actual_volume > norm_volume;
        """
        cur.execute(query)
        rows = cur.fetchall()
        conn.close()

        report = [
            f"📊 <b>ОТЧЁТ АУДИТА УТЕЧЕК БЮДЖЕТА (REAL SQL)</b>",
            f"⏰ <i>Дата проверки: {now}</i>\n",
            f"⚠️ <b>Обнаружено аномалий в БД: {len(rows)}</b>\n"
        ]

        if not rows:
            report.append("✅ <b>Перерасходов не обнаружено! Все списания в пределах нормативов.</b>")
        else:
            for r in rows:
                trx_id, depot, item, norm, actual, dev, dev_pct = r
                report.append(
                    f"🔴 <b>[АХТУНГ] {trx_id} — {depot}</b>\n"
                    f"   • Номенклатура: {item}\n"
                    f"   • Норма: {norm} л | Факт: {actual} л\n"
                    f"   • Перерасход: <b>+{dev} л (+{dev_pct}%)</b>\n"
                )

        report.append("\n💡 <i>Источник: SQLite mustang_depot.db (Таблица: gsm_logs)</i>")
        return "\n".join(report)

    except Exception as e:
        return f"❌ Ошибка выполнения SQL-запроса: {e}"

if __name__ == "__main__":
    print(analyze_leaks())
