from aiogram import types
from aiogram.filters import Command
from tts_engine import speak
import os

@dp.message(Command("tts"))
async def tts_command(message: types.Message):
    text = message.text.replace("/tts", "").strip() or "Привет от A18."
    await message.answer("🎙️ Генерирую речь...")
    file_path = speak(text)
    if file_path:
        await message.answer_voice(types.InputFile(file_path))
        try:
            os.remove(file_path)
        except:
            pass
    else:
        await message.answer("❌ Ошибка генерации речи.")
