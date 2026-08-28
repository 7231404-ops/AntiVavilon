import os
import asyncio
from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command
from core.a18_module import BaseModule
from core.a18_context import A18Context

router = Router()

class Module(BaseModule):
    def __init__(self, context: A18Context):
        super().__init__(name="telegram_bot", context=context)
        self.bot_token = os.getenv("BOT_TOKEN", "")
        self.bot = None
        self.dp = None
        self._polling_task = None

    async def start(self):
        print("[TelegramBot Module] Инициализация бота...")
        if not self.bot_token:
            print("[TelegramBot Warning] BOT_TOKEN не задан в .env! Бот работает в автономном режиме.")
            return

        self.bot = Bot(token=self.bot_token)
        self.dp = Dispatcher()
        self.dp.include_router(router)

        # Передаем шину событий в объект бота для использования в хендлерах
        self.bot['bus'] = self.bus
        self.bot['registry'] = self.registry

        # Подписываемся на завершение визуальной генерации для отправки в чат
        self.bus.subscribe("visual:completed", self.on_visual_completed)

        # Запуск polling в фоновой асинхронной задаче
        self._polling_task = asyncio.create_task(self.dp.start_polling(self.bot))
        print("[TelegramBot Module] Бот @A18_SYSTEMS_bot успешно запущен!")

    async def on_visual_completed(self, event_name: str, data: dict):
        chat_id = data.get("chat_id")
        audio_path = data.get("audio_path")
        script = data.get("script", "")

        if self.bot and chat_id and audio_path and os.path.exists(audio_path):
            caption = f"🎙 **Радио-102 Сценарий:**\n{script[:400]}"
            audio_file = types.FSInputFile(audio_path)
            await self.bot.send_audio(chat_id=chat_id, audio=audio_file, caption=caption, parse_mode="Markdown")

    async def stop(self):
        if self._polling_task:
            self._polling_task.cancel()
        if self.bot:
            await self.bot.session.close()
        print("[TelegramBot Module] Бот остановлен.")

# === ХЕНДЛЕРЫ КОМАНД БОТА ===

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🎙 **AntiVavilon & Радио-102 A18 Systems**\n\n"
        "Команды управления:\n"
        "• `/video <тема>` — Русский дикторский анонс\n"
        "• `/videokk <тема>` — Қазақша радио-анонсы (голос Айгуль)"
    )

@router.message(Command("video"))
async def cmd_video(message: types.Message, bot: Bot):
    text = message.text.replace("/video", "").strip() or "Анонс прямого эфира Радио-102"
    bus = bot['bus']
    await message.answer("🇷🇺 Запуск генерации русского дикторского анонса...")
    await bus.publish("visual:generate", {
        "prompt": text,
        "lang": "ru",
        "chat_id": message.chat.id,
        "output_name": f"radio_ru_{message.message_id}"
    })

@router.message(Command("videokk"))
async def cmd_videokk(message: types.Message, bot: Bot):
    text = message.text.replace("/videokk", "").strip() or "Радио-102 жаңа эфир анонсы"
    bus = bot['bus']
    await message.answer("🇰🇿 Қазақша радио-анонс жасау басталды (AigulNeural)...")
    await bus.publish("visual:generate", {
        "prompt": text,
        "lang": "kk",
        "chat_id": message.chat.id,
        "output_name": f"radio_kk_{message.message_id}"
    })
