#!/usr/bin/env python3
# A18 OS - GSM Stock Matrix & Safety Threshold Checker

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.expanduser("~/data/mustang_depot.db")

def get_stock_matrix():
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # Симуляция/Расчет остатков в резервуарах депо
    stocks = [
        {"depot": "ТЧ-20 Костанай", "item": "Дизельное топливо (Л-0.2-62)", "current": 45000, "min": 20000, "unit": "л"},
        {"depot": "ТЧ-20 Костанай", "item": "Масло моторное М-14В2", "current": 1800, "min": 2500, "unit": "л"},
        {"depot": "Депо Сороковая", "item": "Дизельное топливо (Л-0.2-62)", "current": 12000, "min": 15000, "unit": "л"}
    ]
    
    report = [
        f"📦 <b>МАТРИЦА ОСТАТКОВ ГСМ (A18 STOCK MATRIX)</b>",
        f"⏰ <i>Состояние на: {now}</i>\n"
    ]
    
    for s in stocks:
        pct = (s['current'] / s['min']) * 100
        if s['current'] >= s['min']:
            status = "🟢 В НОРМЕ"
        elif s['current'] >= s['min'] * 0.7:
            status = "🟡 ВНИМАНИЕ (Требуется пополнение)"
        else:
            status = "🔴 КРИТИЧЕСКИЙ ОСТАТОК"
            
        report.append(
            f"🏬 <b>{s['depot']}</b> — {s['item']}\n"
            f"   • Текущий остаток: <b>{s['current']:,} {s['unit']}</b> (Мин. порог: {s['min']:,} {s['unit']})\n"
            f"   • Статус: <b>{status}</b>\n"
        )
        
    report.append("💡 <i>Авто-контроль резервуаров A18 OS.</i>")
    return "\n".join(report)

if __name__ == "__main__":
    print(get_stock_matrix())
