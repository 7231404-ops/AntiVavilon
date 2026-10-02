#!/usr/bin/env python3
import sqlite3
import os
import sys

# Подключаем рендерер из соседнего файла
sys.path.insert(0, os.path.dirname(__file__))
from web_view import render_html, DB_PATH

def add_song(title, artist, tuning, key_tone, content, tags=""):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO songs (title, artist, tuning, key_tone, content, tags)
            VALUES (?, ?, ?, ?, ?, ?);
        """, (title, artist, tuning, key_tone, content, tags))
        conn.commit()
        song_id = cursor.lastrowid
        print(f"✅ Композиция добавлена с ID: {song_id}")

    # Автоматический перерендер статической страницы
    html = render_html()
    out_file = os.path.expanduser("~/AntiVavilon/web/static/chords.html")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"🔄 Страница {out_file} автоматически обновлена.")
    return song_id

if __name__ == "__main__":
    if len(sys.argv) >= 6:
        # Прямой вызов: add_song.py "Title" "Artist" "Tuning" "Key" "Content"
        add_song(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    else:
        print("Использование: python3 seed_song.py \"Название\" \"Исполнитель\" \"Строй\" \"Тональность\" \"Текст с аккордами\"")
