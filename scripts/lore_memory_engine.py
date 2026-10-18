#!/usr/bin/env python3
import json
from pathlib import Path
from datetime import datetime

MEM_DIR = Path('/data/data/com.termux/files/home/AntiVavilon/memory_of_kostanay')
STORIES_DIR = MEM_DIR / 'db' / 'stories'
LORE_FILE = MEM_DIR / 'lore_memory.json'

def update_character_memories():
    memory = {}
    if LORE_FILE.exists():
        try:
            memory = json.load(open(LORE_FILE, encoding='utf-8'))
        except Exception:
            memory = {}

    for s_path in STORIES_DIR.glob("*.json"):
        try:
            data = json.load(open(s_path, encoding='utf-8'))
            s_id = data.get('id')
            chars = data.get('characters', [])
            title = data.get('title')
            created = data.get('lifecycle', {}).get('created_at', str(datetime.now()))

            for c in chars:
                if c not in memory:
                    memory[c] = {
                        "known_allies": [],
                        "past_clashes": [],
                        "total_episodes": 0,
                        "last_seen": None
                    }
                
                # Запоминаем участников сцены
                for other in chars:
                    if other != c and other not in memory[c]["known_allies"]:
                        memory[c]["known_allies"].append(other)
                
                # Запоминаем сюжет
                clash_entry = f"{s_id}: {title}"
                if clash_entry not in memory[c]["past_clashes"]:
                    memory[c]["past_clashes"].append(clash_entry)
                
                memory[c]["total_episodes"] = len(memory[c]["past_clashes"])
                memory[c]["last_seen"] = created
        except Exception:
            pass

    with open(LORE_FILE, 'w', encoding='utf-8') as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)
    print(f"[OK] Память персонажей обновлена ({len(memory)} сущностей сохранено в lore_memory.json)")

if __name__ == "__main__":
    update_character_memories()
