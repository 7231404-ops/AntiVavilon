#!/usr/bin/env python3
"""Сводный отчёт по лидам B2C: товары, маржа, план (Пункт 8 ПУЛЬТА)."""
import os
from collections import Counter
from modules.ecommerce_engine.lead_logger import _read_leads, TARGET_POOL

def main():
    rows = _read_leads()
    if not rows:
        print("[-] Лидов нет. Начните с lead_logger.py")
        return

    by_item = Counter()
    total = 0
    for it, _, m in rows:
        by_item[it] += m
        total += m

    print("=" * 60)
    print("  B2C ЛИДЫ — СВОДНЫЙ ОТЧЁТ")
    print("=" * 60)
    
    for name, s in sorted(by_item.items(), key=lambda x: -x[1]):
        cnt = sum(1 for it, _, _ in rows if it == name)
        print(f"  {name:32} {cnt:>2} шт  {s:>8} KZT")
        
    print("-" * 60)
    print(f"  Лидов всего: {len(rows)}")
    print(f"  Маржа:       {total:>8} KZT")
    print(f"  План:        {TARGET_POOL:>8} KZT")
    
    pct = min((total / TARGET_POOL * 100), 100.0)
    bar_len = 20
    filled = int(pct // 5)
    bar = "█" * filled + "░" * (bar_len - filled)
    
    print(f"  Прогресс:    {pct:>6.1f}%")
    print(f"  [{bar}]")
    print("=" * 60)

if __name__ == "__main__":
    main()
