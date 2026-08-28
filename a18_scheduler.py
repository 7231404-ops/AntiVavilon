# -*- coding: utf-8 -*-
import os
import time
import requests
import subprocess
from datetime import datetime

CHAT_ID = "1853566764"
# Вытягиваем токен из окружения или ищем файл конфигурации ядра
TOKEN_PATH = "/data/data/com.termux/files/home/AntiVavilon/data/token.txt"

def get_bot_token():
    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, 'r') as f:
            return f.read().strip()
    # Если токена нет в файле, попробуем вытащить из переменных окружения
    return os.environ.get("TELEGRAM_BOT_TOKEN", "")

def send_telegram_report(text):
    token = get_bot_token()
    if not token:
        print("[🔴 ОШИБКА] Токен бота не найден. Задайте TELEGRAM_BOT_TOKEN.")
        return False
        
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": f"📋 *АВТОНОМНЫЙ РАПОРТ А18 (ХРОНОС)*\n\n{text}",
        "parse_mode": "Markdown"
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"[🔴 ОШИБКА] Сбой отправки отчета по сети: {e}")
        return False

def run_scheduler_cycle():
    print("[⚙️] Хронос-модуль запущен. Формирую первый слепок...")
    
    # Запускаем аналитический модуль и перехватываем его вывод
    try:
        result = subprocess.run(['python', 'a18_analytics.py'], capture_output=True, text=True, encoding='utf-8')
        report_text = result.stdout
    except Exception as e:
        report_text = f"Ошибка генерации аналитики: {e}"

    # Отправляем тестовый рапорт при запуске
    send_telegram_report(report_text)
    print("[🟢 УСПЕХ] Стартовый рапорт отправлен оператору.")

    # Переходим на сетку контроля: 3 раза в сутки
    # Интервалы проверки: 08:00, 15:00, 22:00 по времени Костаная
    target_hours = [8, 15, 22]
    
    while True:
        now = datetime.now()
        # Если текущий час в нашей сетке и мы еще не отправляли отчет в этом часе
        if now.hour in target_hours and now.minute == 0:
            print(f"[⏱️] Наступило время отчета ({now.hour}:00). Сбор данных...")
            try:
                res = subprocess.run(['python', 'a18_analytics.py'], capture_output=True, text=True, encoding='utf-8')
                text_to_send = res.stdout
            except Exception as e:
                text_to_send = f"Ошибка генерации: {e}"
                
            send_telegram_report(text_to_send)
            time.sleep(60) # Спим минуту, чтобы избежать повторной отправки
        time.sleep(30) # Проверка пульса каждые 30 секунд

if __name__ == "__main__":
    run_scheduler_cycle()
