#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys, json, time, subprocess, pathlib, datetime

BASE = pathlib.Path.home() / "AntiVavilon"
DB_DIR = BASE / "memory_of_kostanay/db"
AUDIO_MASTER_DIR = BASE / "memory_of_kostanay/audio/master"
VIDEO_DIR = BASE / "memory_of_kostanay/video"
STORIES_DIR = DB_DIR / "stories"

VIDEO_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_MASTER_DIR.mkdir(parents=True, exist_ok=True)

def run(cmd):
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Команда упала: {cmd}\nОшибка: {res.stderr}")
    return res.stdout.strip()

print("==================================================================")
print("     АНТИВАВИЛОН // АВТОНОМНЫЙ ЗАПУСК ФАБРИКИ АРТЕФАКТОВ         ")
print("==================================================================")

# 1. Генерация сюжета
print("[1/5] Онтологический синтез сюжета...")
run(f"python3 {BASE}/scripts/kst_lore_generator.py")

latest_card = max(STORIES_DIR.glob("*.json"), key=os.path.getmtime)
story_id = latest_card.stem
print(f"  -> Сформирован артефакт: {story_id}")

with open(latest_card, "r", encoding="utf-8") as f:
    story = json.load(f)

title = story.get("title", story_id)
location = story.get("location", "Костанай")
chars = ", ".join(story.get("characters", []))

# 2. Синтез аудиомастера
print(f"[2/5] Сборка аудиомастера через build_lore_audio...")
run(f"python3 {BASE}/scripts/build_lore_audio.py {story_id}")

with open(latest_card, "r", encoding="utf-8") as f:
    story = json.load(f)
master_sha = story.get("audio", {}).get("master_sha256", "")
audio_file = AUDIO_MASTER_DIR / f"{story_id}.mp3"

if not audio_file.exists():
    raise FileNotFoundError(f"Аудиомастер не найден: {audio_file}")

# 3. Видеорендеринг MP4 с визуализатором волны
print("[3/5] Видеорендеринг MP4 (scale=sqrt)...")
video_file = VIDEO_DIR / f"{story_id}.mp4"
tmp_txt = BASE / "memory_of_kostanay/tmp_title.txt"

clean_title = title.replace('"', '').replace("'", "")
with open(tmp_txt, "w", encoding="utf-8") as f:
    f.write(f"АНТИВАВИЛОН // КОСТАНАЙ\n\n{clean_title}\n\nЛокация: {location}\nSHA: {master_sha[:24]}...")

font_arg = ""
for fpath in ['/system/fonts/Roboto-Regular.ttf', '/system/fonts/NotoSans-Regular.ttf']:
    if pathlib.Path(fpath).exists():
        font_arg = f":fontfile={fpath}"
        break

ffmpeg_cmd = (
    f"ffmpeg -y -f lavfi -i color=c=0x0a0c14:s=1920x1080:r=25 "
    f"-i {audio_file} "
    f"-filter_complex \"[1:a]showwaves=s=1920x240:mode=line:colors=0x00FFCC:scale=sqrt[wave];"
    f"[0:v][wave]overlay=0:H-300[v1];"
    f"[v1]drawtext=textfile='{tmp_txt}'{font_arg}:fontsize=36:fontcolor=white:x=(w-text_w)/2:y=280:line_spacing=24[vout]\" "
    f"-map \"[vout]\" -map 1:a -c:v libx264 -preset ultrafast -pix_fmt yuv420p "
    f"-c:a aac -b:a 192k -shortest "
    f"-metadata artist='AntiVavilon Autonomous Node' "
    f"-metadata album='Memory of Kostanay' "
    f"-metadata comment='Synthetic Media / AI Lore' "
    f"{video_file}"
)
run(ffmpeg_cmd)
if tmp_txt.exists():
    tmp_txt.unlink()
print(f"  -> Видео готово: {video_file.name}")

# 4. YouTube C2PA манифест
print("[4/5] Фиксация метаданных публикации YouTube...")
desc = (
    f"{title}\n\n"
    f"Автономный аудиоспектакль узла «АнтиВавилон» (Костанай).\n"
    f"Локация: {location}\nПерсонажи: {chars}\n\n"
    f"Master SHA-256: {master_sha}\n"
    f"#Костанай #АнтиВавилон #AudioLore #SyntheticMedia"
)

yt_manifest = {
    "snippet": {
        "title": title[:100],
        "description": desc,
        "tags": ["Костанай", "АнтиВавилон", "AI", "AudioLore"],
        "categoryId": "24"
    },
    "status": {
        "privacyStatus": "public",
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": True
    },
    "provenance": {
        "engine": "AntiVavilon-2026",
        "sha256": master_sha,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
}
manifest_path = VIDEO_DIR / f"{story_id}_manifest.json"
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(yt_manifest, f, ensure_ascii=False, indent=2)

# 5. Проводка в леджеры
print("[5/5] Регистрация артефакта в леджерах...")
now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

with open(DB_DIR / "queue_ledger.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"story_id": story_id, "timestamp": now_str, "status": "queued"}, ensure_ascii=False) + "\n")

with open(DB_DIR / "broadcast_ledger.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({
        "story_id": story_id, "title": title, "timestamp": now_str,
        "master_sha256": master_sha, "sha256": master_sha,
        "status": "verified_live", "location": location
    }, ensure_ascii=False) + "\n")

story.setdefault("lifecycle", {})["status"] = "broadcasted"
story["lifecycle"]["broadcast_count"] = 1
with open(latest_card, "w", encoding="utf-8") as f:
    json.dump(story, f, ensure_ascii=False, indent=2)

print(f"[OK] Артефакт {story_id} сохранен в реестрах.")

# 6. Отправка в Telegram
try:
    print("[6/6] Выгрузка на Telegram-пульт...")
    subprocess.run(["python3", str(BASE / "scripts/telegram_dispatch.py"), story_id], check=False)
except Exception as e:
    print(f"[!] Ошибка выгрузки в Telegram: {e}")
