#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18 Slavyanskaya Arithmetics & Monetary Counter
Алгоритм: 0 + 0 = 1
Планка транша: 102 400 KZT
"""

TARGET_TRANCHE_KZT = 102400
UNIT_RETAIL_KZT = 8900
UNIT_COST_KZT = 2200
UNIT_MARGIN_KZT = UNIT_RETAIL_KZT - UNIT_COST_KZT

# Расчет необходимой партии
units_needed = -(-TARGET_TRANCHE_KZT // UNIT_MARGIN_KZT)  # Округление вверх
total_turnover = units_needed * UNIT_RETAIL_KZT
total_cost = units_needed * UNIT_COST_KZT
net_profit = units_needed * UNIT_MARGIN_KZT

SLAVIC_RANKS = {
    1: "Един",
    2: "Пара",
    3: "Третее",
    4: "Четверка",
    5: "Пятерик",
    10: "Десяток",
    16: "Шестнадесять (Целевой узел)"
}

print("=" * 55)
print("  ФИНАНСОВЫЙ ОТЧЁТ ТОВАРНОГО УЗЛА A18: SMART STEAM")
print("=" * 55)
print(f"Розничная цена за единицу : {UNIT_RETAIL_KZT:>10} KZT")
print(f"Себестоимость с логистикой: {UNIT_COST_KZT:>10} KZT")
print(f"Чистая маржа с единицы    : {UNIT_MARGIN_KZT:>10} KZT")
print("-" * 55)
print(f"Необходимый объём партии  : {units_needed:>10} шт ({SLAVIC_RANKS.get(units_needed, 'Узел')})")
print(f"Сумма оборота             : {total_turnover:>10} KZT")
print(f"Сумма закупа (оборотные)  : {total_cost:>10} KZT")
print(f"Чистая прибыль (факт)     : {net_profit:>10} KZT")
print("=" * 55)
if net_profit >= TARGET_TRANCHE_KZT:
    delta = net_profit - TARGET_TRANCHE_KZT
    print(f"[✓] Планка 102 400 KZT закрыта с запасом +{delta} KZT.")
print("=" * 55)
