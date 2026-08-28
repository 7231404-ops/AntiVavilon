import asyncio
import os
import edge_tts

VOICES = {
    "ru": "ru-RU-SvetlanaNeural",
    "ru_male": "ru-RU-SvetlanaNeural",
    "ru_female": "ru-RU-SvetlanaNeural",
    "kk": "kk-KZ-AigulNeural",
    "kk_female": "kk-KZ-AigulNeural",
    "kk_male": "kk-KZ-DauletNeural"
}

async def make_speech(text: str, output_path: str, voice_key: str = "ru_male") -> str:
    voice = VOICES.get(voice_key, VOICES["ru_male"])
    
    # Безопасная проверка и создание директории
    dir_name = os.path.dirname(output_path)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)

    # Очищаем текст
    clean_text = text.replace("*", "").replace("`", "").strip()
    if not clean_text:
        clean_text = "Привет от Радио 102!"

    # До 3 попыток при синтезе речи
    for attempt in range(3):
        try:
            communicate = edge_tts.Communicate(clean_text, voice)
            await communicate.save(output_path)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return output_path
        except Exception as e:
            print(f"⚠️ Попытка {attempt + 1} озвучки ({voice}) не удалась: {e}")
            await asyncio.sleep(1)

    raise RuntimeError(f"Не удалось сгенерировать аудио через Edge TTS ({voice}).")
