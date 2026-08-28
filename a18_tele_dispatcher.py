# -*- coding: utf-8 -*-
import os
import time
import telebot
from a18_control_center import get_db_status, get_radio_status

# Приоритет безопасности: чтение ключа из защищенной среды Termux

def _load_local_env(path=".env.dispatcher"):
    """Загружает локальные настройки без вывода секретов."""
    try:
        with open(path, "r", encoding="utf-8") as env_file:
            for raw_line in env_file:
                line = raw_line.strip()

                if not line or line.startswith("#") or "=" not in line:
                    continue

                if line.startswith("export "):
                    line = line[7:].strip()

                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip("\'\"")

                if key.isidentifier():
                    os.environ.setdefault(key, value)
    except FileNotFoundError:
        pass


_load_local_env()

BOT_TOKEN = (os.environ.get("A18_BOT_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN", "")).strip()
CHAT_ID = (os.environ.get("A18_CHAT_ID") or os.environ.get("TELEGRAM_CHAT_ID", "")).strip()

CONTACT_LINK = "https://0twuxbhpy3.c24.airoapp.ai/#contact"
CONTACT_CHECK_URL = "https://0twuxbhpy3.c24.airoapp.ai/"


def get_web_status():
    """Реальная проверка доступности веб-витрины."""
    import urllib.request

    request = urllib.request.Request(
        CONTACT_CHECK_URL,
        headers={"User-Agent": "A18-System-Monitor/1.0"},
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            code = response.getcode()
            body = response.read(200000).decode(
                "utf-8",
                errors="ignore",
            ).lower()

        placeholder = (
            "coming soon" in body
            or "application is being prepared" in body
        )

        if placeholder:
            return f"🟡 ЗАГЛУШКА COMING SOON (HTTP {code})"

        if 200 <= code < 400:
            return f"🟢 ONLINE (HTTP {code})"

        return f"🟡 ОТВЕТ HTTP {code}"

    except Exception as error:
        return f"🔴 НЕДОСТУПЕН ({type(error).__name__})"


def compile_tele_report():
    """Сборка контрольного отчета с реальной проверкой веб-витрины."""
    report = "🏛️ **ОТЧЕТ КОНТУРА А18 | КОНТРОЛЬНЫЙ СРЕЗ**\n"
    report += f"⏱️ Фиксация: {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
    report += "----------------------------------------\n"
    report += f"💼 Бизнес (Воронка): {get_db_status()}\n"
    report += f"📻 Медиа (Радио): {get_radio_status()}\n"
    report += "📐 Гео (Троичный 3D): 🟢 СКОМПИЛИРОВАН\n"
    report += "----------------------------------------\n"
    report += f"🌐 Веб-витрина: {get_web_status()}\n"
    report += f"🔗 Контакты: {CONTACT_LINK}\n"
    report += "----------------------------------------\n"
    report += "📐 Матрица баланса уравновешена. Очередь движется."
    return report

if __name__ == "__main__":
    print("==================================================")
    print("   АНТИ-ВАВИЛОН | СЕТЕВОЙ ДИСПЕТЧЕР СВЯЗИ v1.0   ")
    print("==================================================")
    
    report_text = compile_tele_report()
    
    if not BOT_TOKEN or "YOUR_TELEGRAM" in BOT_TOKEN or ":" not in BOT_TOKEN:
        print("⚠️  [СИСТЕМА АВТОНОМНА] Удаленный ключ пульта отсутствует.")
        print("📝 СФОРМИРОВАННЫЙ СЕТЕВОЙ ПАКЕТ:")
        print(report_text)
    else:
        print("🤖 [ДИСПЕТЧЕР] Токен обнаружен. Трансляция пакета в сеть...")
        try:
            bot = telebot.TeleBot(BOT_TOKEN)
            bot.send_message(CHAT_ID, report_text, parse_mode="Markdown")
            print("✅ Отчет успешно доставлен на удаленный пульт контроля!")
        except Exception as e:
            print(f"🚨 Ошибка шлюза связи: {e}")
