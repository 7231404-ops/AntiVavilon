# -*- coding: utf-8 -*-
import os
import requests
import datetime

# ==============================================================================
# ANTI-BABYLON MONETIZATION CORE (V2.6 - FAULT TOLERANT)
# АЛГОРИТМ: 0+0=1 (Материализация из цифрового поля)
# ЛОГИКА: Фильтрация заглушек + Четный счет
# ПОЛЬЗОВАТЕЛЬ: Сергей Петрович
# ==============================================================================

GUMROAD_ACCESS_TOKEN = os.getenv("GUMROAD_ACCESS_TOKEN", "")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
API_URL = "https://api.gumroad.com/v2/sales"

def get_slavic_alignment(number):
    try:
        integral_part = int(float(number))
        return "Гармонично (Чет)" if integral_part % 2 == 0 else "Динамично (Нечет)"
    except (ValueError, TypeError):
        return "Неопределено"

def is_ascii(s):
    return all(ord(c) < 128 for c in s)

def send_telegram_notification(text):
    # Умный фильтр: если токены содержат заглушки или кириллицу, не отправляем в сеть
    if not TELEGRAM_BOT_TOKEN or "СЮДА" in TELEGRAM_BOT_TOKEN or not is_ascii(TELEGRAM_BOT_TOKEN):
        return
    if not TELEGRAM_CHAT_ID or "СЮДА" in TELEGRAM_CHAT_ID or not is_ascii(TELEGRAM_CHAT_ID):
        return
        
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception:
        pass # Изолируем сбой сети от основного лога

def analyze_monetization():
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    report = []
    report.append("==========================================")
    report.append(f"📊 ОТЧЕТ КАНАЛА УПРАВЛЕНИЯ: {timestamp}")
    report.append("Статус контура: Активен (Режим Anti-Babylon)")
    report.append("------------------------------------------")

    if not GUMROAD_ACCESS_TOKEN or GUMROAD_ACCESS_TOKEN.startswith("ТОКЕН") or not is_ascii(GUMROAD_ACCESS_TOKEN):
        print("[КРИТИЧЕСКАЯ ОШИБКА]: Некорректный формат ключа Gumroad.")
        return None

    headers = {
        "Authorization": f"Bearer {GUMROAD_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.get(API_URL, headers=headers, params={"after": datetime.date.today().isoformat()}, timeout=10)
        
        if response.status_code != 200:
            print(f"[ОШИБКА АВТОРИЗАЦИИ GUMROAD]: Код {response.status_code}")
            return None

        data = response.json()
        sales = data.get("sales", [])

        total_revenue = 0
        total_units = 0

        for sale in sales:
            price_usd = sale.get("price", 0) / 100
            total_revenue += price_usd
            total_units += 1
            product_name = sale.get("product_name", "Цифровой Артефакт")
            alignment = get_slavic_alignment(price_usd)
            report.append(f"• Артефакт: [{product_name}] -> +${price_usd:.2f} ({alignment})")

        report.append("------------------------------------------")
        report.append(f"ВЫГРУЖЕНО ИЗ ПУСТОТЫ (0+0=1): {total_units} ед.")
        report.append(f"ОБЩАЯ МАТЕРИАЛИЗАЦИЯ: ${total_revenue:.2f} USD")
        
        global_alignment = get_slavic_alignment(total_revenue)
        report.append(f"Статус матрицы счисления: {global_alignment}")
        
        # Информируем пользователя о статусе удаленного пульта
        if "СЮДА" in TELEGRAM_BOT_TOKEN or not TELEGRAM_BOT_TOKEN:
            report.append("📢 Уведомления: Локальный режим (Удаленный пульт ожидает оригинальные ключи)")
        else:
            report.append("📢 Уведомления: Дистанционный контур замкнут")
            
        report.append("==========================================")
        
        full_report_text = "\n".join(report)
        print(full_report_text)
        send_telegram_notification(full_report_text)

    except Exception as e:
        print(f"[СИСТЕМНЫЙ СБОЙ]: {str(e)}")

if __name__ == "__main__":
    analyze_monetization()
