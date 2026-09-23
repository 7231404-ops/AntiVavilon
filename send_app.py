import asyncio
from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo

BOT_TOKEN = "ВАШ_ТОКЕН_БОТА"
CHAT_ID = "ВАШ_CHAT_ID"
WEBAPP_URL = "https://garla-v2-dev.loca.lt"

async def main():
    bot = Bot(token=BOT_TOKEN)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Открыть Garla v2", web_app=WebAppInfo(url=WEBAPP_URL))]
        ]
    )
    await bot.send_message(
        chat_id=CHAT_ID,
        text="✨ Нажмите на кнопку ниже для запуска Garla v2 Mini App:",
        reply_markup=kb
    )
    await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
