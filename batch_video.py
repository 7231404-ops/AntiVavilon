import os
import glob
from auto_video_generator import generate_video

MEDIA_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/media")
VIDEO_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/videos")

TITLES = {
    "01_jingle.mp3": "ДЖИНГЛ АНТИВАВИЛОН",
    "02_intro.mp3": "ЭФИР 102 FM",
    "03_news_kostanay_multilingual.mp3": "СВОДКА НОВОСТЕЙ КЗ / РУ / EN",
    "04_deepmind_story_ru.mp3": "ЭВОЛЮЦИЯ ИИ: DEEPMIND",
    "05_agi_concept_ru.mp3": "ЧТО ТАКОЕ НАСТОЯЩИЙ AGI?",
    "06_agi_impact_ru.mp3": "ЦИВИЛИЗАЦИОННЫЙ СДВИГ AGI",
    "07_agi_preparation_ru.mp3": "СТРАТЕГИЯ ГОТОВНОСТИ К AGI"
}

def build_all():
    mp3_files = glob.glob(os.path.join(MEDIA_DIR, "*.mp3"))
    for mp3 in mp3_files:
        name = os.path.basename(mp3)
        title = TITLES.get(name, "A18 СМЫСЛЫ БУДУЩЕГО")
        out_name = name.replace(".mp3", "_tiktok.mp4")
        out_path = os.path.join(VIDEO_DIR, out_name)
        if not os.path.exists(out_path):
            generate_video(name, title, out_name)
        else:
            print(f"⏩ Уже готово: {out_name}")

if __name__ == "__main__":
    build_all()
