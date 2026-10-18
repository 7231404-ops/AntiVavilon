#!/usr/bin/env python3
import os
import sys
import json
import hashlib
import subprocess
from datetime import datetime
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon" / "memory_of_kostanay"
DB_DIR = BASE_DIR / "db"
STORIES_DIR = DB_DIR / "stories"
AUDIO_MASTER = BASE_DIR / "audio" / "master"
INDEX_FILE = DB_DIR / "index.json"
EPOCH_FILE = DB_DIR / "epoch_hash.txt"

def calculate_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def determine_era(year):
    try:
        y = int(year)
    except (ValueError, TypeError):
        return "Не определена"
    if y < 1954:
        return "Доцелинный период"
    elif 1954 <= y <= 1969:
        return "Целинная эпопея"
    elif 1970 <= y <= 1990:
        return "Индустриальный расцвет (КСК)"
    elif 1991 <= y <= 1999:
        return "Эпоха перемен (1990-е)"
    else:
        return "Современный Костанай"

def get_next_id():
    STORIES_DIR.mkdir(parents=True, exist_ok=True)
    existing = list(STORIES_DIR.glob("kst-*.json"))
    if not existing:
        return "kst-000001"
    nums = [int(p.stem.split("-")[1]) for p in existing if p.stem.split("-")[1].isdigit()]
    next_num = max(nums) + 1 if nums else 1
    return f"kst-{next_num:06d}"

def update_epoch_snapshot(index_data):
    raw_bytes = json.dumps(index_data, sort_keys=True, ensure_ascii=False).encode("utf-8")
    epoch_hash = hashlib.sha256(raw_bytes).hexdigest()
    with open(EPOCH_FILE, "w", encoding="utf-8") as f:
        f.write(f"{epoch_hash}  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  count:{len(index_data)}\n")
    return epoch_hash

def rebuild_epoch():
    if not INDEX_FILE.exists():
        print("[!] Индекс отсутствует.")
        return
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        index = json.load(f)
    epoch = update_epoch_snapshot(index)
    print(f"[OK] Epoch rebuilt: {epoch}")
    print(f"[OK] Снимок зафиксирован в {EPOCH_FILE.name}")

def register_story(raw_audio_path, title, author, district, year, tags, transcript_text="", source="voice_gateway", status="review"):
    story_id = get_next_id()
    AUDIO_MASTER.mkdir(parents=True, exist_ok=True)
    master_audio = AUDIO_MASTER / f"{story_id}.mp3"

    cmd = [
        "ffmpeg", "-y", "-i", str(raw_audio_path),
        "-ar", "44100", "-ac", "1", "-b:a", "128k",
        str(master_audio)
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg conversion failed for {raw_audio_path}")

    raw_sha = calculate_sha256(raw_audio_path)
    master_sha = calculate_sha256(master_audio)
    y = int(year)
    era = determine_era(y)

    story_data = {
        "schema_version": 1,
        "id": story_id,
        "title": title,
        "author": author,
        "district": district,
        "temporal": {
            "year_from": y,
            "year_to": y,
            "era": era
        },
        "tags": tags if isinstance(tags, list) else [t.strip() for t in tags.split(",")],
        "audio": {
            "master_file": f"{story_id}.mp3",
            "master_sha256": master_sha,
            "raw_sha256": raw_sha
        },
        "transcript": {
            "version": 1,
            "source": source,
            "text": transcript_text,
            "status": "completed" if transcript_text else "pending",
            "edited_at": None
        },
        "lifecycle": {
            "status": status,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "broadcast_count": 0,
            "last_broadcast": None
        }
    }

    story_file = STORIES_DIR / f"{story_id}.json"
    with open(story_file, "w", encoding="utf-8") as f:
        json.dump(story_data, f, ensure_ascii=False, indent=2)

    index = []
    if INDEX_FILE.exists():
        try:
            with open(INDEX_FILE, "r", encoding="utf-8") as f:
                index = json.load(f)
        except Exception:
            index = []

    index.append({
        "id": story_id,
        "title": title,
        "district": district,
        "year": y,
        "era": era,
        "tags": story_data["tags"],
        "master_sha256": master_sha,
        "status": status,
        "created_at": story_data["lifecycle"]["created_at"]
    })

    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    epoch = update_epoch_snapshot(index)
    print(f"[OK] Артефакт {story_id} зафиксирован. Epoch: {epoch[:16]}... Эпоха: {era}")
    return story_id

def get_next_broadcast_story():
    """Выбор одобренной истории с наименьшим числом выходов в эфир (Fair Rotation)"""
    if not STORIES_DIR.exists():
        return None
    approved = []
    for sf in sorted(STORIES_DIR.glob("kst-*.json")):
        try:
            with open(sf, "r", encoding="utf-8") as f:
                data = json.load(f)
            lifecycle = data.get("lifecycle", {})
            status = lifecycle.get("status", data.get("status"))
            if status in ["approved", "featured"]:
                approved.append(data)
        except Exception:
            continue
    if not approved:
        return None
    approved.sort(key=lambda x: (
        x.get("lifecycle", {}).get("broadcast_count", 0),
        x.get("lifecycle", {}).get("created_at", "")
    ))
    return approved[0]

def mark_broadcasted(story_id):
    """Фиксация факта выхода в эфир"""
    story_file = STORIES_DIR / f"{story_id}.json"
    if not story_file.exists():
        return False
    with open(story_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("lifecycle", {})
    data["lifecycle"]["status"] = "broadcasted"
    data["lifecycle"]["broadcast_count"] = data["lifecycle"].get("broadcast_count", 0) + 1
    data["lifecycle"]["last_broadcast"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(story_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return True

def print_memory_stats():
    if not INDEX_FILE.exists():
        print("Летопись пуста.")
        return
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        index = json.load(f)

    districts = {}
    eras = {}
    tags_count = {}
    for item in index:
        d = item.get("district", "Не указан")
        e = item.get("era", determine_era(item.get("year", 0)))
        districts[d] = districts.get(d, 0) + 1
        eras[e] = eras.get(e, 0) + 1
        for t in item.get("tags", []):
            tags_count[t] = tags_count.get(t, 0) + 1

    epoch_val = EPOCH_FILE.read_text().strip() if EPOCH_FILE.exists() else "Н/Д"

    print("=" * 55)
    print("ГЕОГРАФИЯ И СРЕЗ ПАМЯТИ КОСТАНАЯ")
    print(f"Всего свидетельств: {len(index)}")
    print(f"Снимок эпохи: {epoch_val}")
    print("-" * 55)
    print("РАСПРЕДЕЛЕНИЕ ПО РАЙОНАМ:")
    for dist, count in sorted(districts.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {dist:<20}: {count} записей")
    print("-" * 55)
    print("РАСПРЕДЕЛЕНИЕ ПО ЭПОХАМ:")
    for era_name, count in sorted(eras.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {era_name:<30}: {count} записей")
    print("-" * 55)
    print("ТЕМАТИЧЕСКОЕ ОБЛАКО ПАМЯТИ (ТЕГИ):")
    for tag, c in sorted(tags_count.items(), key=lambda x: x[1], reverse=True):
        print(f"  #{tag:<18}: {c} упоминаний")
    
    next_s = get_next_broadcast_story()
    if next_s:
        print("-" * 55)
        print(f"СЛЕДУЮЩИЙ В ЭФИР: {next_s['id']} - {next_s['title']} (эфиров: {next_s.get('lifecycle', {}).get('broadcast_count', 0)})")
    print("=" * 55)

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "--stats"
    if action == "--rebuild-epoch":
        rebuild_epoch()
    elif action == "--stats":
        print_memory_stats()

def get_next_story_audio():
    """Возвращает информацию и путь к мастер-файлу следующей одобренной истории"""
    story = get_next_broadcast_story()
    if not story:
        return None
    story_id = story.get("id")
    audio_path = AUDIO_MASTER / f"{story_id}.mp3"
    if not audio_path.exists():
        return None
    return {
        "id": story_id,
        "title": story.get("title", "Без названия"),
        "district": story.get("district", "Костанай"),
        "audio_path": str(audio_path),
        "lifecycle": story.get("lifecycle", {})
    }

def mark_queued(story_id):
    """Фиксация постановки истории в эфирную очередь плейлиста"""
    story_file = STORIES_DIR / f"{story_id}.json"
    if not story_file.exists():
        return False
    with open(story_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("lifecycle", {})
    if data["lifecycle"].get("status") in ["approved", "featured"]:
        data["lifecycle"]["status"] = "queued_for_broadcast"
        data["lifecycle"]["queued_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(story_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    return True

LEDGER_FILE = BASE_DIR / "db" / "broadcast_ledger.jsonl"

def log_broadcast_event(story_id):
    """Атомарная запись факта выхода артефакта в эфир в неизменяемый леджер"""
    story_file = STORIES_DIR / f"{story_id}.json"
    if not story_file.exists():
        return False
    with open(story_file, "r", encoding="utf-8") as f:
        story = json.load(f)

    event_record = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "event": "story_broadcast_start",
        "story_id": story_id,
        "title": story.get("title", "Без названия"),
        "district": story.get("district", "Костанай"),
        "era": story.get("temporal", {}).get("era", "Не определена"),
        "master_sha256": story.get("audio", {}).get("master_sha256", "Н/Д")
    }

    LEDGER_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LEDGER_FILE, "a", encoding="utf-8") as lf:
        lf.write(json.dumps(event_record, ensure_ascii=False) + "\n")

    return True

QUEUE_LEDGER_FILE = BASE_DIR / "db" / "queue_ledger.jsonl"

def log_queue_event(story_id, scheduled_offset_sec, master_sha256=None):
    """Фиксация включения артефакта в эфирный плейлист (Intent)"""
    if not master_sha256:
        try:
            s_path = BASE_DIR / "db" / "stories" / f"{story_id}.json"
            if s_path.exists():
                with open(s_path, 'r', encoding='utf-8') as sf:
                    s_data = json.load(sf)
                master_sha256 = s_data.get('audio', {}).get('master_sha256')
        except Exception:
            pass

    record = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "event": "story_queued",
        "story_id": story_id,
        "master_sha256": master_sha256,
        "offset_seconds": round(scheduled_offset_sec, 2)
    }
    QUEUE_LEDGER_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(QUEUE_LEDGER_FILE, "a", encoding="utf-8") as qf:
        qf.write(json.dumps(record, ensure_ascii=False) + "\n")
    return True
