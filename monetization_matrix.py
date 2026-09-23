import sqlite3
from datetime import datetime

# Славянская арифметика коэффициентов достатка
SLAVIC_MULTIPLIERS = {
    1: {"name": "Азъ", "boost": 1.0, "vip_discount": 0.05, "desc": "Базовый поток осознания"},
    2: {"name": "Боги", "boost": 1.2, "vip_discount": 0.10, "desc": "Превосходящая структура"},
    3: {"name": "Вѣди", "boost": 1.5, "vip_discount": 0.15, "desc": "Информационный капитал"},
    4: {"name": "Глаголь", "boost": 1.8, "vip_discount": 0.20, "desc": "Ударный сигнал монетизации"},
    5: {"name": "Добро", "boost": 2.1, "vip_discount": 0.25, "desc": "Накопление изобилия"}
}

def generate_harvest_plan():
    # 0 вложений + 0 стартовых затрат = 1 активный модуль монетизации
    base_price_kzt = 20000
    active_tier = SLAVIC_MULTIPLIERS[5] # Добро (созидание капитала)
    
    special_price = int(base_price_kzt * (1 - active_tier["vip_discount"]))
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = (
        f"[{timestamp}] МОНЕТИЗАЦИЯ | Матрица: {active_tier['name']} | "
        f"VIP-тариф: {special_price} ₸ (скидка {int(active_tier['vip_discount']*100)}%) | "
        f"Коэффициент отдачи: x{active_tier['boost']}"
    )
    
    conn = sqlite3.connect('/data/data/com.termux/files/home/AntiVavilon/tubeteika_admin.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO logs (event) VALUES (?)', (report,))
    conn.commit()
    conn.close()
    
    print("\n" + "="*52)
    print("💰 АЛГОРИТМ МОНЕТИЗАЦИИ 0+0=1 (МАТРИЦА 'ДОБРО')")
    print("="*52)
    print(f"Базовый тариф:    {base_price_kzt} ₸ / месяц")
    print(f"Сакральный тариф: {special_price} ₸ / месяц")
    print(f"Эффект:           {active_tier['desc']}")
    print(f"Статус БД:        ✅ Зафиксировано в отчёт бота")
    print("="*52 + "\n")

if __name__ == "__main__":
    generate_harvest_plan()
