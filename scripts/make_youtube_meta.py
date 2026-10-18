#!/usr/bin/env python3
import sys
import json
from pathlib import Path

BASE_DIR = Path('/data/data/com.termux/files/home/AntiVavilon')
STORIES_DIR = BASE_DIR / 'memory_of_kostanay' / 'db' / 'stories'

def generate_yt_package(story_id):
    story_path = STORIES_DIR / f"{story_id}.json"
    if not story_path.exists():
        print(f"Ошибка: {story_id} не найден.")
        return

    with open(story_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    title = data.get('title', story_id)
    chars = ", ".join(data.get('characters', []))
    location = data.get('location', 'Костанай')

    description = f"""{title}

Художественный аудиоспектакль локального лора города Костанай.
Локация: {location}
Действующие лица: {chars}

------------------------------------------------------------------
[ИНФОРМАЦИЯ О СОЗДАНИИ КОНТЕНТА / AI DISCLOSURE]
Голосовые партии персонажей и драматургический сюжет синтезированы 
автономным узлом «АнтиВавилон» (Костанай) с применением нейросетевых 
инструментов генерации текста и синтеза речи (TTS). 
Контент носит экспериментальный художественный характер.
Master SHA-256: {data.get('audio', {}).get('master_sha256', 'N/A')}
------------------------------------------------------------------
#Костанай #АнтиВавилон #AudioLore #SyntheticMedia #AI
"""

    api_payload = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": ["Костанай", "АнтиВавилон", "Аудиоспектакль", "AI Lore"],
            "categoryId": "24"
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True
        }
    }

    out_file = BASE_DIR / 'memory_of_kostanay' / f"{story_id}_youtube_meta.json"
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump(api_payload, f, ensure_ascii=False, indent=2)

    print("==================================================================")
    print(f"       ПАКЕТ ДЛЯ YOUTUBE СФОРМИРОВАН: {story_id}")
    print("==================================================================")
    print(description)
    print(f"[OK] Манифест с флагом containsSyntheticMedia сохранен: {out_file.name}")

if __name__ == "__main__":
    sid = sys.argv[1] if len(sys.argv) > 1 else "kst-lore-000013"
    generate_yt_package(sid)
