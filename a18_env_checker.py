import os

def check_env():
    print("[EnvChecker] Проверка конфигурации .env...")
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    bot_token = os.getenv("BOT_TOKEN", "")

    if not gemini_key:
        print("[EnvChecker Warning] ⚠️ GEMINI_API_KEY не задан в .env! Используется локальный сценарий.")
    else:
        print("[EnvChecker] ✅ GEMINI_API_KEY обнаружен.")

    if not bot_token:
        print("[EnvChecker Warning] ⚠️ BOT_TOKEN не задан в .env! Бот работает в автономном режиме.")
    else:
        print("[EnvChecker] ✅ BOT_TOKEN обнаружен.")

if __name__ == "__main__":
    check_env()
