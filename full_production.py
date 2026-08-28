import os
import time
import urllib.parse
import subprocess
import requests
import random
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
PROMPTS_DIR = BASE_DIR / "generator_prompts"
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

neg_file = PROMPTS_DIR / "negative_prompt.txt"
negative_text = neg_file.read_text(encoding="utf-8").strip() if neg_file.exists() else ""

scenes = [
    ("scene_01", "scene_01_prompt.txt"),
    ("scene_02", "scene_02_prompt.txt"),
    ("scene_03", "scene_03_prompt.txt"),
    ("scene_04", "scene_04_prompt.txt"),
    ("scene_05", "scene_05_prompt.txt"),
    ("scene_06", "scene_06_prompt.txt"),
    ("final", "final_prompt.txt")
]

print("="*60)
print("[*] ЗАПУСК ДОГЕНЕРАЦИИ С РОТАЦИЕЙ ШЛЮЗОВ")
print("="*60)

generated_images = []

for scene_id, prompt_file in scenes:
    out_img = OUTPUTS_DIR / f"{scene_id}.png"
    p_path = PROMPTS_DIR / prompt_file

    # 1. Проверка кэша: если файл уже есть и валиден (> 10 Кб), пропускаем
    if out_img.exists() and out_img.stat().st_size > 10240:
        print(f"[i] [{scene_id}] уже готов на диске, пропуск.")
        generated_images.append(out_img)
        continue

    prompt_text = p_path.read_text(encoding="utf-8").strip()
    encoded_p = urllib.parse.quote(prompt_text)
    encoded_n = urllib.parse.quote(negative_text[:200])

    # Список альтернативных шлюзов
    endpoints = [
        f"https://image.pollinations.ai/prompt/{encoded_p}?width=1280&height=720&model=turbo&nologo=true&seed={random.randint(10000, 99999)}",
        f"https://image.pollinations.ai/prompt/{encoded_p}?width=1280&height=720&model=flux&nologo=true&seed={random.randint(10000, 99999)}"
    ]

    success = False
    for ep in endpoints:
        print(f"[+] Рендер [{scene_id}] через резервный канал...")
        try:
            headers = {"User-Agent": f"Mozilla/5.0 (Android; Termux; rv:{random.randint(110,125)}.0)"}
            r = requests.get(ep, headers=headers, timeout=90)
            if r.status_code == 200 and len(r.content) > 10240:
                with open(out_img, "wb") as f:
                    f.write(r.content)
                print(f"    [OK] Сохранено: {out_img.name}")
                generated_images.append(out_img)
                success = True
                break
            else:
                print(f"    [!] Ответ шлюза: {r.status_code}, переключение...")
                time.sleep(3)
        except Exception as e:
            print(f"    [!] Сбой соединения: {e}")
            time.sleep(3)

    if not success:
        print(f"[!] Не удалось получить [{scene_id}] прямо сейчас.")
    
    time.sleep(2)

print("\n" + "="*60)
print("[*] СБОРКА ТАЙМЛАЙНА И МОНТАЖ (FFMPEG)")
print("="*60)

valid_images = [img for img in generated_images if img.exists() and img.stat().st_size > 10240]

if not valid_images:
    print("[!] Нет готовых кадров для сборки.")
    exit(1)

concat_file = OUTPUTS_DIR / "concat_list.txt"
with open(concat_file, "w", encoding="utf-8") as f:
    for img in valid_images:
        f.write(f"file '{img.resolve()}'\n")
        f.write("duration 4\n")
    f.write(f"file '{valid_images[-1].resolve()}'\n")

video_output = OUTPUTS_DIR / "AntiVavilon_Storyboard.mp4"
cmd = [
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0", "-i", str(concat_file),
    "-vf", "fps=25,format=yuv420p,scale=1280:720",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    str(video_output)
]

res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode == 0:
    print(f"\n[OK] Фильм успешно собран: {video_output}")
    os.system(f"cp {video_output} /sdcard/Download/ 2>/dev/null || true")
    os.system(f"cp {OUTPUTS_DIR}/*.png /sdcard/Download/ 2>/dev/null || true")
    print("[+] Все файлы экспортированы в /sdcard/Download/")
else:
    print(f"[!] Ошибка ffmpeg: {res.stderr}")
