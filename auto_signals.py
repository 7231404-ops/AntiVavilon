import requests, json, time

BOT_TOKEN = "ВАШ_ТОКЕН_БОТА"  # Токен твоего Telegram-бота
CHANNEL_ID = "@ваш_канал"     # Ссылка на твой канал или Chat ID

def send_crypto_signal():
    try:
        url = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
        r = requests.get(url, timeout=5).json()
        price = float(r['price'])

        tp1 = round(price * 1.015, 2)
        tp2 = round(price * 1.03, 2)
        sl = round(price * 0.985, 2)

        signal = f"""🚨 **АВТО-СИГНАЛ: BTC/USDT (LONG)**

📈 Точка входа: ${price}
🎯 Цель 1: ${tp1} (+1.5%)
🎯 Цель 2: ${tp2} (+3.0%)
🛑 Стоп-лосс: ${sl} (-1.5%)
⚙️ Плечо: 5x - 10x

💳 Доступ в закрытую VIP-группу: https://a18.systems"""

        if BOT_TOKEN != "ВАШ_ТОКЕН_БОТА":
            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                          json={"chat_id": CHANNEL_ID, "text": signal, "parse_mode": "Markdown"})
            print("✅ Сигнал автоматически отправлен в Telegram!")
        else:
            print("ℹ️ Токен бота не указан. Сигнал сгенерирован локально:")
            print(signal)

    except Exception as e:
        print(f"Ошибка публикации сигнала: {e}")

if __name__ == '__main__':
    send_crypto_signal()
