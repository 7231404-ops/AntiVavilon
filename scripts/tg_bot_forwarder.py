import asyncio
import os
import sys
from telethon import TelegramClient, events

# Конфигурация узла A18
API_ID = 39033823
API_HASH = "fc86a93c65224a3f2d2b327ccc8323fa"
BOT_TOKEN = "REDACTED_TG_TOKEN"

# Путь к сессии бота
SESSION_DIR = os.path.expanduser('~/AntiVavilon/sessions')
os.makedirs(SESSION_DIR, exist_ok=True)
SESSION_PATH = os.path.join(SESSION_DIR, 'citadel_bot')

async def main():
    print("[A18] Инициализация Citadel Bot Gateway...")
    bot = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    
    await bot.start(bot_token=BOT_TOKEN)
    me = await bot.get_me()
    print(f"\n==========================================")
    print(f"✓ БОТ УСПЕШНО ЗАПУЩЕН В СЕТИ A18!")
    print(f"Имя: {me.first_name}")
    print(f"Юзернейм: @{me.username}")
    print(f"ID бота: {me.id}")
    print(f"==========================================\n")
    print("[*] Шлюз активен. Ожидание команд и сообщений...")

    @bot.on(events.NewMessage(pattern='/start'))
    async def start_handler(event):
        sender = await event.get_sender()
        chat_id = event.chat_id
        await event.respond(
            f"⚔ Контур A18 Citadel на связи!\n\n"
            f"Ваш Telegram Chat ID: `{chat_id}`\n"
            f"Статус узла: АКТИВЕН\n"
            f"Мониторинг ленты готов к маршрутизации."
        )
        print(f"[LOG] Получен /start от {sender.first_name} | Chat ID: {chat_id}")

    await bot.run_until_disconnected()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[!] Остановка бота пользователем.")
