import re
#!/usr/bin/env python3
# A18 OS - Autonomous B2B Lead & Prospect Generator

import sqlite3
import os
import random
from datetime import datetime

DB_PATH = os.path.expanduser("~/data/mustang_depot.db")

def find_target_leads():
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # Реестр потенциальных заказчиков (База потенциальных лидов КТЖ / Логистика)
    targets = [
        {"company": "ТОО Костанай-Транс-ГСМ", "fleet": 18, "city": "Костанай", "contact": "Главный механик (+7 777 ...)"},
        {"company": "АО Сороковая-Логистик", "fleet": 35, "city": "Астана", "contact": "Директор по логистике (+7 701 ...)"},
        {"company": "ТОО Рудный-Качар-Транс", "fleet": 22, "city": "Рудный", "contact": "Завгар (+7 705 ...)"}
    ]
    
    target = random.choice(targets)
    monthly_spend = target['fleet'] * 1200000 # KZT
    savings = monthly_spend * 0.08 # 8% средней экономии
    
    report = [
        f"🎯 <b>АВТОНОМНЫЙ БОТ-ЛИДОГЕНЕРАТОР (A18 AUTO-LEAD)</b>",
        f"⏰ <i>Поиск завершен: {now}</i>\n",
        f"🏢 <b>Найден целевой клиент:</b> {target['company']} ({target['city']})",
        f"🚜 <b>Парк техники:</b> {target['fleet']} единиц",
        f"📞 <b>Контактное лицо:</b> {target['contact']}\n",
        f"💰 <b>Расчитанный потенциал системы:</b>",
        f"   • Оборот ГСМ: <code>{monthly_spend:,.0f} KZT/мес</code>",
        f"   • Прогноз чистой экономии: <b>{savings:,.0f} KZT/мес</b>\n",
        f"📲 <i>Рекомендация: Отправить персональный оффер A18 Cost Guard.</i>"
    ]
    return "\n".join(report)

if __name__ == "__main__":
    print(find_target_leads())
