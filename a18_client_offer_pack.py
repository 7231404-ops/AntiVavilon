#!/usr/bin/env python3
# A18 OS - Commercial Offer & ROI Calculator for B2B Clients

import secrets
from datetime import datetime

def generate_full_offer(company_name="ООО Логистика-Транс", fleet_size=15):
    now = datetime.now().strftime("%Y-%m-%d")
    
    # Расчет потенциальной экономии для клиента
    avg_fuel_spend_monthly = fleet_size * 1200000 # KZT на 1 технику в месяц
    estimated_savings_min = avg_fuel_spend_monthly * 0.05 # 5% минимальная усушка/слив
    estimated_savings_max = avg_fuel_spend_monthly * 0.12 # 12% при завышении смет
    
    token = secrets.token_hex(4).upper()
    
    offer = [
        f"🏆 <b>КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ: ВНЕДРЕНИЕ A18 COST GUARD</b>",
        f"🗓️ <i>Дата: {now} | Заказчик: <b>{company_name}</b></i>\n",
        f"📊 <b>Анализ парка техники ({fleet_size} ед.):</b>",
        f"   • Оцениваемый оборот ГСМ в месяц: <code>{(avg_fuel_spend_monthly * fleet_size):,.0f} KZT</code>",
        f"   • Прогнозируемая экономия утечек (5-12%): <b>от {estimated_savings_min:,.0f} до {estimated_savings_max:,.0f} KZT / мес</b>\n",
        f"⚡ <b>Что входит в поставку A18 OS:</b>",
        f"   1. Автономный модуль контроля SQLite (без абонентской платы за сервер)",
        f"   2. Telegram-бот с 7 кнопками управления и мгновенным аудитом",
        f"   3. Физические триггеры блокировки завышений норм в БД",
        f"   4. Авто-генератор актов списания и утренних рапортов\n",
        f"🔐 <b>Тестовый токен доступа к демо-контуру:</b> <code>DEMO-{token}</code>",
        f"💰 <b>Стоимость внедрения под ключ:</b> <code>450,000 KZT</code> (Окупаемость $< 10$ дней)\n",
        f"🚀 <i>Сформировано через A18 Sovereign Business Engine.</i>"
    ]
    return "\n".join(offer)

if __name__ == "__main__":
    print(generate_full_offer())
