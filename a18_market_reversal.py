# -*- coding: utf-8 -*-
import requests
import time
import gc
from a18_bukvica_weight import BUKVICA_NUMS

def calculate_ticker_weight(ticker):
    total = 0
    clean_ticker = ticker.lower().replace("usdt", "").replace("rub", "")
    for char in clean_ticker:
        total += BUKVICA_NUMS.get(char, 1)
    root = total
    while root > 9:
        root = sum(int(d) for d in str(root))
    return total, root if root > 0 else 1

def analyze_reversal_001(symbol="BTCUSDT"):
    print(f"\n==================================================")
    print(f"📈 СКАНИРОВАНИЕ РЫНКА А18 // ТИКЕР: {symbol}")
    print(f"==================================================")

    total_weight, root_index = calculate_ticker_weight(symbol)
    print(f"🧬 Вес тикера: {total_weight} | Коренной Индекс Лада: {root_index}")

    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=15m&limit=15"
    try:
        resp = requests.get(url, timeout=5)
        candles = resp.json()
    except Exception as e:
        print(f"❌ Ошибка получения котировок: {e}")
        return

    closes = [float(c[4]) for c in candles]
    highs = [float(c[2]) for c in candles]
    lows = [float(c[3]) for c in candles]

    recent_ranges = [highs[i] - lows[i] for i in range(-6, -1)]
    avg_range = sum(recent_ranges) / len(recent_ranges)
    last_range = highs[-1] - lows[-1]
    current_price = closes[-1]

    is_compressed = avg_range < (current_price * 0.003)
    is_impulse = last_range > (avg_range * 1.5)

    print(f"📊 Средний диапазон: {avg_range:.2f} | Последний импульс: {last_range:.2f}")

    if is_compressed and is_impulse:
        direction = "🟢 LONG (Покупка)" if closes[-1] > closes[-2] else "🔴 SHORT (Продажа)"
        tp = current_price * (1 + 0.012 * (root_index / 5)) if "LONG" in direction else current_price * (1 - 0.012 * (root_index / 5))
        sl = current_price * 0.996 if "LONG" in direction else current_price * 1.004

        print("\n⚡ 🔥 ФАЗОВЫЙ ПЕРЕХОД 0+0 => 1 ОБНАРУЖЕН! 🔥 ⚡")
        print(f"🎯 СИГНАЛ РАЗВОРОТА: {direction}")
        print(f"💵 Точка входа: {current_price:.2f}")
        print(f"🎯 Take-Profit (Лад x{root_index}): {tp:.2f}")
        print(f"🛡️ Stop-Loss: {sl:.2f}")
    else:
        print("🟡 Состояние рынка: Накопление / Ожидание фазового перехода (0+0).")

    # Принудительная очистка памяти
    del candles, closes, highs, lows
    gc.collect()

if __name__ == "__main__":
    tickers = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
    for t in tickers:
        analyze_reversal_001(t)
        time.sleep(1) # Мягкая задержка для сохранения RAM
