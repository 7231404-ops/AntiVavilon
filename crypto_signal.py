import requests

try:
    url = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
    r = requests.get(url, timeout=5).json()
    price = float(r['price'])
    
    tp1 = round(price * 1.015, 2)
    tp2 = round(price * 1.03, 2)
    sl = round(price * 0.985, 2)
    
    signal = f"""🚨 **СИГНАЛ: BTC/USDT (LONG)**
📈 Точка входа: ${price}
🎯 Цель 1: ${tp1} (+1.5%)
🎯 Цель 2: ${tp2} (+3.0%)
🛑 Стоп-лосс: ${sl} (-1.5%)
⚙️ Плечо: 5x - 10x
"""
    print(signal)
    with open('last_signal.txt', 'w', encoding='utf-8') as f:
        f.write(signal)
    print("✅ Сигнал сгенерирован и сохранен в last_signal.txt")
except Exception as e:
    print(f"Ошибка получения данных: {e}")
