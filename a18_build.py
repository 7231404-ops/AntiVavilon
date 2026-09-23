import math
import wave
import struct
import subprocess
from PIL import Image, ImageDraw, ImageFont

# 1. Создаем красивый фон (темно-синий градиент с золотым центром) 1920x1080
width, height = 1920, 1080
bg = Image.new("RGB", (width, height), (5, 5, 20))
draw_bg = ImageDraw.Draw(bg)
# Золотое свечение в центре
for i in range(200):
    # Яркость плавно уменьшается от 255 до 55 (создаем эффект свечения)
    bright = 255 - i
    color = (int(212 * bright / 255), int(175 * bright / 255), int(55 * bright / 255))
    draw_bg.ellipse([width/2 - 200 + i, height/2 - 200 + i, width/2 + 200 - i, height/2 + 200 - i], outline=color)
# 2. Создаем слой для текста
overlay = Image.new("RGBA", bg.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

# 3. Загружаем скачанный шрифт (указываем NotoSans.ttf)
font_large = ImageFont.truetype("NotoSans.ttf", 100)
font_medium = ImageFont.truetype("NotoSans.ttf", 60)

# 4. Пишем идеальный текст на казахском (никаких ошибок ИИ!)
text_main = "ҚҰРМЕТТІ ӘРІПТЕС!"
text_sub = "СТАНЦИЯ ЖЕЛЕЗОРУДНАЯ"
text_year = "2026"

# Рисуем текст с золотой обводкой
draw.text((width/2, height/2 - 80), text_main, font=font_large, fill=(255, 215, 0, 255), anchor="mm")
draw.text((width/2, height/2 + 40), text_sub, font=font_medium, fill=(255, 255, 255, 255), anchor="mm")
draw.text((width/2, height/2 + 150), text_year, font=font_medium, fill=(200, 200, 200, 255), anchor="mm")

# Собираем кадр
final_frame = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
final_frame.save("frame.png")

# 5. Генерация звука 432 Гц (10 секунд)
def make_sound(filename="sound_432.wav", freq=432, duration=10, sample_rate=44100):
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        frames = b''.join(struct.pack('h', int(32767 * 0.5 * math.sin(2 * math.pi * freq * t / sample_rate))) for t in range(sample_rate * duration))
        wav_file.writeframes(frames)

make_sound()

# 6. Сборка видео через FFmpeg
print("Собираю видео...")
subprocess.run([
    "ffmpeg", "-y", 
    "-loop", "1", "-i", "frame.png", 
    "-i", "sound_432.wav",
    "-c:v", "libx264", "-t", "10", "-pix_fmt", "yuv420p",
    "output_diploma.mp4"
])

print("Готово! Файл output_diploma.mp4 создан в папке ~/AntiVavilon")
