import os
import asyncio
from modules.visual.video_builder import build_video_post

SERIES = [
    ("media/radio/02_СПЕКТАКЛЬ_Совет_Трикстеров_Насреддин_Алдар_Иван.mp3", "media/output/video_02_tricksters_council.mp4", "Радио-102 • Совет Трикстеров: Насреддин, Алдар-Көсе и Иван-Дурак"),
    ("media/radio/03_СПЕКТАКЛЬ_Шелковый_Путь_Китайский_Чай_Рельс.mp3", "media/output/video_03_silkroad_rail.mp4", "Радио-102 • Шёлковый Путь: Китайский Фарфор, Рельс и Диспетчер"),
    ("media/radio/04_СПЕКТАКЛЬ_Сказка_Кощей_БабаЯга_Фотон.mp3", "media/output/video_04_koschei_photon.mp4", "Радио-102 • Сказка: Кощей с SHA-256, Баба-Яга и Фотон"),
    ("media/radio/05_СПЕКТАКЛЬ_Дон_Кихот_и_Степной_Ветер.mp3", "media/output/video_05_don_quixote_wind.mp4", "Радио-102 • Дон Кихот и Степной Ветер Костаная"),
    ("media/radio/06_СПЕКТАКЛЬ_Научные_Частушки_и_Степное_Терме.mp3", "media/output/video_06_chastushki_terme.mp4", "Радио-102 • Научный Баттл: Частушки vs Терме")
]

async def render_all_series():
    print("\n🎬 [A18 Video Studio] Пакетный рендеринг видео-серии для соцсетей (1080x1080)...")
    for audio, out_video, title in SERIES:
        a_path = os.path.abspath(audio)
        v_path = os.path.abspath(out_video)
        if os.path.exists(a_path):
            print(f"\n• Рендеринг: {os.path.basename(out_video)}...")
            await build_video_post(audio_path=a_path, output_video_path=v_path, script_text=title)
            print(f"  ✅ Готов ролик: {v_path}")
        else:
            print(f"  Пропуск (файл {audio} не найден)")
    print("\n🌟 Вся видео-серия успешно запечена в media/output/!\n")

if __name__ == "__main__":
    asyncio.run(render_all_series())
