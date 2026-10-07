#!/usr/bin/env python3
import asyncio
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
import edge_tts

OUT_DIR = Path.home() / "AntiVavilon/media/generated_videos"
OUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = OUT_DIR / "roadmap_vertical.png"
AUDIO_PATH = OUT_DIR / "roadmap_vertical_voice.mp3"
FINAL_VIDEO = Path("/sdcard/Download/Roadmap_TCH20_Shorts.mp4")

SCRIPT_TEXT = (
    "Суверенный узел AntiVavilon TCH-20 в Костанае. "
    "Фаза один: Автономное радиовещание на частоте 432 Герца прямо со смартфона через Termux. "
    "Фаза два: Алгоритм ноль плюс ноль равно один, локальная казна и пиринговая сеть. "
    "Фаза три: Полная защита данных и цифровой суверенитет без западных серверов. "
    "Подключайтесь к экосистеме через официальный телеграм-шлюз A18 SYSTEMS."
)

def create_vertical_slide():
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), color=(10, 14, 23))
    draw = ImageDraw.Draw(img)

    # Верхний баннер
    draw.rectangle([(0, 0), (w, 180)], fill=(18, 25, 40))
    draw.text((60, 50), "АВТОНОМНЫЙ УЗЕЛ TCH-20", fill=(255, 255, 255))
    draw.text((60, 110), "КОСТАНАЙ • ВЕЩАНИЕ 432 Гц • ТЕРМУКС", fill=(0, 230, 153))

    cards = [
        {"phase": "ФАЗА 1-2 | СТАРТ", "title": "АВТОНОМНЫЙ КОНТУР", "desc": ["• Радио-102 (432 Гц) со смартфона", "• Termux-сервер без облаков", "• Алгоритм 0+0=1 в действии"], "color": (230, 75, 60)},
        {"phase": "ФАЗА 3 | МАСШТАБ", "title": "КАЗНА И ТОКЕНИЗАЦИЯ", "desc": ["• Приём капитала и шлюзы", "• Автономные ИИ-агенты", "• Пиринговая сеть нод"], "color": (40, 140, 230)},
        {"phase": "ФАЗА 4 | ЗАЩИТА", "title": "СУВЕРЕНИТЕТ ДАННЫХ", "desc": ["• Независимость от цензуры", "• Полная приватность баз", "• Распределённая инфраструктура"], "color": (30, 190, 120)},
        {"phase": "ФАЗА 5 | АНТИВАВИЛОН", "title": "ГЛОБАЛЬНАЯ СЕТЬ", "desc": ["• Объединение городов", "• Суверенная экономика", "• Победа живого духа"], "color": (150, 70, 230)}
    ]

    card_y = 220
    card_h = 340
    card_w = 960
    start_x = 60

    for card in cards:
        draw.rectangle([(start_x, card_y), (start_x + card_w, card_y + card_h)], fill=(17, 22, 34), outline=card["color"], width=3)
        draw.rectangle([(start_x, card_y), (start_x + card_w, card_y + 70)], fill=card["color"])
        draw.text((start_x + 30, card_y + 15), card["phase"], fill=(255, 255, 255))
        draw.text((start_x + 30, card_y + 90), card["title"], fill=card["color"])
        
        y_text = card_y + 150
        for line in card["desc"]:
            draw.text((start_x + 30, y_text), line, fill=(220, 230, 240))
            y_text += 55

        card_y += 370

    # Нижняя плашка с ПРАВИЛЬНЫМ юзернеймом
    draw.rectangle([(0, h - 160), (w, h)], fill=(14, 20, 32))
    draw.text((60, h - 115), "ВХОД В ШЛЮЗ: @A18_SYSTEMS_bot", fill=(0, 230, 153))

    img.save(IMAGE_PATH)
    print(f"[+] Вертикальный слайд готов: {IMAGE_PATH}")

async def render_voice():
    comm = edge_tts.Communicate(SCRIPT_TEXT, "ru-RU-DmitryNeural")
    await comm.save(str(AUDIO_PATH))
    print(f"[+] Озвучка готова: {AUDIO_PATH}")

def build_video():
    cmd_len = f"ffprobe -i {AUDIO_PATH} -show_entries format=duration -v quiet -of csv='p=0'"
    duration = float(subprocess.check_output(cmd_len, shell=True).decode().strip())
    print(f"[*] Длительность: {duration:.2f} сек.")

    # Плавный скролл снизу вверх или легкий зум для динамики
    cmd_ffmpeg = (
        f'ffmpeg -y -loop 1 -i "{IMAGE_PATH}" -i "{AUDIO_PATH}" '
        f'-filter_complex "[0:v]scale=2160x3840,zoompan=z=\'min(zoom+0.0002,1.1)\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d={int(duration*25)}:s=1080x1920:fps=25[v]" '
        f'-map "[v]" -map 1:a -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest "{FINAL_VIDEO}"'
    )
    subprocess.run(cmd_ffmpeg, shell=True, check=True)
    print(f"✅ ВЕРТИКАЛЬНЫЙ РОЛИК ГОТОВ: {FINAL_VIDEO}")

if __name__ == "__main__":
    create_vertical_slide()
    asyncio.run(render_voice())
    build_video()
