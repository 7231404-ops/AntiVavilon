#!/usr/bin/env python3
import os
import asyncio
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

OUT_DIR = Path.home() / "AntiVavilon/media/generated_videos"
OUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = OUT_DIR / "roadmap_slide.png"
AUDIO_PATH = OUT_DIR / "roadmap_voice.mp3"
FINAL_VIDEO = Path("/sdcard/Download/Roadmap_TCH20_Autonomous.mp4")

SCRIPT_TEXT = (
    "Дорожная карта суверенного узла AntiVavilon TCH-20. "
    "Фаза один: Запуск автономного вещания Радио-102 на частоте 432 Герца и локальной казны в Костанае. "
    "Фаза два: Масштабирование пиринговой сети, токенизация шлюзов и алгоритм ноль плюс ноль равно один. "
    "Фаза три: Глобальный выход, распределённый цифровой суверенитет и защита данных. "
    "Будущее создается прямо сейчас со смартфона. Присоединяйтесь к экосистеме."
)

def create_roadmap_image():
    # Создаем холст 1280x720 (формат видео)
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), color=(10, 16, 26))
    draw = ImageDraw.Draw(img)

    # Заголовок
    draw.rectangle([(0, 0), (w, 90)], fill=(18, 30, 49))
    draw.text((w // 2 - 280, 25), "ДОРОЖНАЯ КАРТА ЭКОСИСТЕМЫ TCH-20", fill=(255, 255, 255))
    draw.text((w // 2 - 190, 60), "АВТОНОМНЫЙ ЦИФРОВОЙ СУВЕРЕНИТЕТ (432 Гц)", fill=(0, 230, 153))

    # Сетка этапов
    cols = [
        {"years": "1-2 ГОДА", "title": "СТАРТ И ВЕЩАНИЕ", "items": ["• Радио-102 Костанай (432 Гц)", "• Локальный хаб в Termux", "• Матричный шлюз 0+0=1"], "color": (220, 80, 50)},
        {"years": "3 ГОДА", "title": "МАСШТАБИРОВАНИЕ", "items": ["• Токенизация и казна", "• Сеть автономных нод", "• Автономный ИИ-конвейер"], "color": (40, 140, 220)},
        {"years": "4 ГОДА", "title": "МЕЖДУНАРОДНЫЙ ШЛЮЗ", "items": ["• Пиринговый обмен", "• Суверенная юрисдикция", "• Защита от цензуры"], "color": (30, 180, 120)},
        {"years": "5 ЛЕТ", "title": "ГЛОБАЛЬНЫЙ ХАБ", "items": ["• Мировая сеть AntiVavilon", "• Тысячи узлов", "• Полная автономность"], "color": (140, 80, 220)}
    ]

    col_w = 270
    start_x = 45
    card_y = 120
    card_h = 480

    for i, col in enumerate(cols):
        cx = start_x + i * (col_w + 30)
        # Карточка этапа
        draw.rectangle([(cx, card_y), (cx + col_w, card_y + card_h)], fill=(20, 26, 38), outline=col["color"], width=2)
        # Шапка этапа
        draw.rectangle([(cx, card_y), (cx + col_w, card_y + 70)], fill=col["color"])
        draw.text((cx + 15, card_y + 12), col["years"], fill=(255, 255, 255))
        draw.text((cx + 15, card_y + 40), col["title"], fill=(255, 255, 255))
        
        # Пункты
        y_text = card_y + 90
        for item in col["items"]:
            draw.text((cx + 15, y_text), item, fill=(210, 220, 230))
            y_text += 50

    # Нижняя плашка
    draw.rectangle([(0, h - 70), (w, h)], fill=(15, 22, 33))
    draw.text((60, h - 45), "AntiVavilon Node • Костанай • Эфир: :8088 • Вход: @A18_SYSTEMS_bot", fill=(0, 230, 153))

    img.save(IMAGE_PATH)
    print(f"[+] Слайд инфографики сгенерирован: {IMAGE_PATH}")

async def render_voice():
    comm = edge_tts.Communicate(SCRIPT_TEXT, "ru-RU-DmitryNeural")
    await comm.save(str(AUDIO_PATH))
    print(f"[+] Аудиодорожка синтезирована: {AUDIO_PATH}")

def build_video():
    # Получаем длительность аудио через ffprobe
    cmd_len = f"ffprobe -i {AUDIO_PATH} -show_entries format=duration -v quiet -of csv='p=0'"
    duration = float(subprocess.check_output(cmd_len, shell=True).decode().strip())
    print(f"[*] Длительность аудио: {duration:.2f} сек.")

    # Рендерим видео с плавным динамическим зумом камеры (Ken Burns)
    cmd_ffmpeg = (
        f'ffmpeg -y -loop 1 -i "{IMAGE_PATH}" -i "{AUDIO_PATH}" '
        f'-filter_complex "[0:v]scale=8000x4500,zoompan=z=\'min(zoom+0.0003,1.15)\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d={int(duration*25)}:s=1280x720:fps=25[v]" '
        f'-map "[v]" -map 1:a -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest "{FINAL_VIDEO}"'
    )
    subprocess.run(cmd_ffmpeg, shell=True, check=True)
    print(f"✅ ВИДЕО ГОТОВО: {FINAL_VIDEO} ({FINAL_VIDEO.stat().st_size // 1024} КБ)")

if __name__ == "__main__":
    create_roadmap_image()
    asyncio.run(render_voice())
    build_video()
