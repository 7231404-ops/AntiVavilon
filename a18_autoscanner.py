# -*- coding: utf-8 -*-
import sqlite3
import time
import requests
import os
from datetime import datetime
from a18_bukvica_weight import BUKVICA_NUMS

DB_EVENTS = os.path.expanduser("~/AntiVavilon/data/a18_events.db")

def init_db():
    conn = sqlite3.connect(DB_EVENTS)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS signals 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, symbol TEXT, direction TEXT, price REAL, tp REAL, sl REAL, root_index INT)''')
    conn.commit()
    conn.close()

def scan_symbol(symbol):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=15m&limit=15"
    try:
        resp = requests.get(url, timeout=5)
        candles = resp.json()
        closes = [float(c[4]) for c in candles]
        highs = [float(c[2]) for c in candles]
        lows = [float(c[3]) for c in candles]

        recent_ranges = [highs[i] - lows[i] for i in range(-6, -1)]
        avg_range = sum(recent_ranges) / len(recent_ranges)
        last_range = highs[-1] - lows[-1]
        current_price = closes[-1]

        is_compressed = avg_range < (current_price * 0.003)
        is_impulse = last_range > (avg_range * 1.5)

        if is_compressed and is_impulse:
            # Расчет Лада
            clean = symbol.lower().replace("usdt", "")
            tot = sum(BUKVICA_NUMS.get(ch, 1) for ch in clean)
            root = tot
            while root > 9:
                root = sum(int(d) for d in str(root))
            root = root if root > 0 else 1

            direction = "LONG" if closes[-1] > closes[-2] else "SHORT"
            tp = current_price * (1 + 0.012 * (root / 5)) if direction == "LONG" else current_price * (1 - 0.012 * (root / 5))
            sl = current_price * 0.996 if direction == "LONG" else current_price * 1.004

            conn = sqlite3.connect(DB_EVENTS)
            c = conn.cursor()
            c.execute("INSERT INTO signals (timestamp, symbol, direction, price, tp, sl, root_index) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), symbol, direction, current_price, tp, sl, root))
            conn.commit()
            conn.close()
            print(f"🔥 [СИГНАЛ 0+0=>1 ЗАПИСАНВ СУБД] {symbol} {direction} @ {current_price:.2f}")
        else:
            print(f"🟡 [{symbol}] Рынок зажат (0+0). Ожидание импульса.")
    except Exception as e:
        print(f"⚠️ Ошибка сканирования {symbol}: {e}")

if __name__ == "__main__":
    init_db()
    for s in ["BTCUSDT", "ETHUSDT", "SOLUSDT"]:
        scan_symbol(s)
