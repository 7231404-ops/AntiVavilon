import os
import asyncio
from datetime import datetime
from core.a18_kernel import A18Kernel
from modules.visual.ai_editor import generate_radio_script
from modules.visual.tts_engine import synthesize_speech
from modules.visual.video_builder import build_video_post

async def create_musical_video_gift(recipient: str, occasion: str, sender: str = "", lang: str = "ru"):
    """
    Генератор персональных музыкальных видео-подарков для Радио-102.
    """
    print(f"\n=======================================================")
    print(f"🎁 СОЗДАНИЕ МУЗЫКАЛЬНОГО ВИДЕО-ПОДАРКА ДЛЯ: {recipient}")
    print(f"=======================================================\n")

    kernel = A18Kernel()
    await kernel.boot()

    # 1. Формирование промпта для диктора Радио-102
    if lang == "kk":
        prompt = f"Радио-102 эфирі. {recipient} мырзаны {occasion} қуанышты оқиғасымен құттықтау. Тілек білдіруші: {sender or 'Радио-102 ұжымы'}."
    else:
        prompt = f"Радио-102 в эфире! Персональное радио-поздравление для {recipient} по поводу: {occasion}. От кого: {sender or 'Слушателей Радио-102'}."

    print(f"[Gift Engine] Генерация праздничного сценария ({lang})...")
    script = await generate_radio_script(prompt, lang=lang)
    print(f"[Gift Script] 🎙 {script[:120]}...\n")

    # 2. Озвучка праздничного трека
    clean_name = "".join(c for c in recipient if c.isalnum() or c in (' ', '_')).rstrip().replace(' ', '_').lower()
    output_name = f"gift_{clean_name}_{lang}"
    audio_path = f"media/output/{output_name}.mp3"
    video_path = f"media/output/{output_name}.mp4"

    print(f"[Gift TTS] Синтез радио-голоса ведущего...")
    tts_ok = await synthesize_speech(script, audio_path, lang=lang)

    # 3. Запек брендированного MP4 видео-подарка
    if tts_ok:
        print(f"[Gift Video] Сборка праздничного MP4 видеопоста 1080x1080...")
        video_ok = await build_video_post(audio_path, video_path, script_text=script)

        if video_ok:
            print(f"\n=======================================================")
            print(f"✅ МУЗЫКАЛЬНЫЙ ВИДЕО-ПОДАРОК ГОТОВ!")
            print(f"• Файл: {video_path}")
            print(f"• Аудио: {audio_path}")
            print(f"=======================================================\n")

            # Отправка события в Шину Событий
            await kernel.context.event_bus.publish("visual:completed", {
                "recipient": recipient,
                "script": script,
                "audio_path": audio_path,
                "video_path": video_path,
                "status": "GIFT_CREATED"
            })

    await kernel.shutdown()

if __name__ == "__main__":
    # Тестовый музыкальный видео-подарок
    asyncio.run(
        create_musical_video_gift(
            recipient="Сергей Петрович",
            occasion="Успешный запуск модульной системы A18 Kernel v2 и музыкального контура Радио-102",
            sender="Команда AntiVavilon OS",
            lang="ru"
        )
    )
