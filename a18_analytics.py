# -*- coding: utf-8 -*-
import sqlite3
import os
from datetime import datetime

DB_PATH = '/data/data/com.termux/files/home/AntiVavilon/data/mustang_depot.db'

# Простейшая матрица Буквицы (числовые значения древних знаков для анализа)
BUKVICA_WEIGHTS = {
    'а': 1, 'б': 2, 'в': 3, 'г': 4, 'д': 5, 'е': 6, 'ж': 7, 'з': 8, 'и': 9,
    'к': 10, 'л': 20, 'м': 30, 'н': 40, 'о': 50, 'п': 60, 'р': 70, 'с': 80, 'т': 90,
    'у': 400, 'ф': 500, 'х': 600, 'ц': 900, 'ч': 90, 'ш': 0, 'щ': 0, 'ь': 0, 'ы': 0, 'ъ': 0,
    'э': 6, 'ю': 100, 'я': 5
}

def get_word_weight(name):
    """Вычисление веса объекта по славянскому счету"""
    weight = 0
    for char in name.lower():
        if char in BUKVICA_WEIGHTS:
            weight += BUKVICA_WEIGHTS[char]
    return weight

def run_matrix_analysis():
    print("==================================================")
    print("      СЛАВЯНСКИЙ АНАЛИТИЧЕСКИЙ КОНТУР А18         ")
    print("     Алгоритм: 0+0=1 | Буквица | Живой Счет       ")
    print("==================================================")
    
    if not os.path.exists(DB_PATH):
        print("❌ Ошибка: База данных Mustang не найдена.")
        return
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Извлекаем предприятия для анализа матрицы
    cursor.execute("SELECT name, type, city, status FROM enterprises")
    rows = cursor.fetchall()
    
    if not rows:
        print("⚠️ Матрица пуста. Проведите масштабирование в боте.")
        conn.close()
        return
        
    print(f"📊 Анализ объектов в сетке (Всего: {len(rows)}):\n")
    
    for idx, row in enumerate(rows, 1):
        name, sector, city, status = row
        weight = get_word_weight(name)
        
        # Реализация алгоритма Лада 0+0=1 (Определение потенциала перехода из нуля в единицу)
        if "Холодный" in status or "В разработке" in status:
            potency = "0 + 0 => Инициировать контакт (Требуется действие)"
            target_revenue = (weight * 1000) if weight > 0 else 150000
        else:
            potency = "1 => Контур в активной разработке"
            target_revenue = (weight * 5000)
            
        print(f"{idx}. 🏢 {name} ({city})")
        print(f"   Сектор: {sector} | 🚦 Статус: {status}")
        print(f"   ⚖️ Цифровой вес Буквицы: {weight}")
        print(f"   📈 Вектор монетизации: {potency}")
        print(f"   💰 Расчетный потенциал сделки: {target_revenue:,} ₸")
        print("--------------------------------------------------")
        
    conn.close()

if __name__ == "__main__":
    run_matrix_analysis()
