import json
import re
import os
import sqlite3
from auto_trainer import scan_and_auto_learn

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DICT_FILE = os.path.join(BASE_DIR, "dictionary.json")
DB_FILE = os.path.join(BASE_DIR, "antivavilon.db")

def apply_learned_rules(text: str) -> str:
    scan_and_auto_learn(text)

    if os.path.exists(DICT_FILE):
        with open(DICT_FILE, 'r', encoding='utf-8') as f:
            dictionary = json.load(f)

        processed = text
        for term, phonetic in dictionary.items():
            pattern = re.compile(r'\b' + re.escape(term) + r'\b', re.IGNORECASE)
            processed = pattern.sub(phonetic, processed)
    else:
        processed = text

    processed = re.sub(r'(\d+)\s*кВ', r'\1 кило-вольт', processed)
    processed = re.sub(r'(\d+)\s*В', r'\1 вольт', processed)
    return processed

def add_new_rule(term: str, phonetic: str):
    if os.path.exists(DICT_FILE):
        with open(DICT_FILE, 'r', encoding='utf-8') as f:
            dictionary = json.load(f)
    else:
        dictionary = {}

    dictionary[term] = phonetic
    with open(DICT_FILE, 'w', encoding='utf-8') as f:
        json.dump(dictionary, f, ensure_ascii=False, indent=2)

    return f"Зафиксировано: '{term}' -> '{phonetic}'"
