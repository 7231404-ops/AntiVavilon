import json
import re
import os
import sqlite3

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DICT_FILE = os.path.join(BASE_DIR, "dictionary.json")
DB_FILE = os.path.join(BASE_DIR, "antivavilon.db")

ENGLISH_PHONETICS = {
    'A': 'Эй', 'B': 'Би', 'C': 'Си', 'D': 'Ди', 'E': 'И', 'F': 'Эф',
    'G': 'Джи', 'H': 'Эйч', 'I': 'Ай', 'J': 'Джей', 'K': 'Кей', 'L': 'Эл',
    'M': 'Эм', 'N': 'Эн', 'O': 'О', 'P': 'Пи', 'Q': 'Кью', 'R': 'Ар',
    'S': 'Эс', 'T': 'Ти', 'U': 'Ю', 'V': 'Вэ', 'W': 'Дабл-ю', 'X': 'Икс',
    'Y': 'Игрек', 'Z': 'Зет'
}

def auto_phonetize_word(word: str) -> str:
    clean_word = word.upper()
    parts = []
    digits = {"0":"Ноль", "1":"Один", "2":"Два", "3":"Три", "4":"Четыре", "5":"Пять", "6":"Шесть", "7":"Семь", "8":"Восемь", "9":"Девять"}
    for char in clean_word:
        if char in ENGLISH_PHONETICS:
            parts.append(ENGLISH_PHONETICS[char])
        elif char in digits:
            parts.append(digits[char])
        else:
            parts.append(char)
    return "-".join(parts)

def scan_and_auto_learn(raw_text: str):
    if not os.path.exists(DICT_FILE):
        return

    with open(DICT_FILE, 'r', encoding='utf-8') as f:
        dictionary = json.load(f)

    unlearned_words = re.findall(r'\b[A-Za-z0-9]{2,8}\b', raw_text)
    new_learned_count = 0
    
    for word in unlearned_words:
        if word.upper() in [k.upper() for k in dictionary.keys()] or word.isdigit():
            continue

        generated_phonetic = auto_phonetize_word(word)
        dictionary[word] = generated_phonetic
        new_learned_count += 1
        
        try:
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute('INSERT INTO learning_logs (raw_text, processed_text) VALUES (?, ?)', 
                           (f"[AUTO_LEARN] {word}", generated_phonetic))
            conn.commit()
            conn.close()
        except Exception:
            pass

    if new_learned_count > 0:
        with open(DICT_FILE, 'w', encoding='utf-8') as f:
            json.dump(dictionary, f, ensure_ascii=False, indent=2)

if __name__ == '__main__':
    print("🤖 Модуль авто-обучения зафиксирован.")
