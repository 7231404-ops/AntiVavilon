import os
import asyncio
import glob
from modules.visual.video_builder import build_video_post

async def make_theater_videos():
    print("\n🎬 [Video Theater] Запуск рендеринга видеоспектаклей для соцсетей (1080x1080)...")
    
    # 1. Берем первый спектакль (Самовар, Холодильник, Чайник)
    audio_path = os.path.abspath("media/radio/01_СПЕКТАКЛЬ_Кухонный_совет_Самовар_Холодильник.mp3")
    output_video = os.path.abspath("media/output/video_theater_samovar_physics.mp4")
    
    if os.path.exists(audio_path):
        print(f"• Рендеринг видеопоста: {os.path.basename(audio_path)}...")
        ok = await build_video_post(
            audio_path=audio_path,
            output_video_path=output_video,
            script_text="Радио-102 • Кухонный совет: Самовар, Немецкий Холодильник и Чайник"
        )
        if ok:
            print(f"\n✅ Видеоспектакль 1080x1080 успешно запечён:")
            print(f"👉 {output_video}\n")
    else:
        print("Аудиофайл спектакля не найден. Сначала выполните a18_mega_troupe_generator.py")

if __name__ == "__main__":
    asyncio.run(make_theater_videos())
