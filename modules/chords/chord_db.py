#!/usr/bin/env python3
import sqlite3
import os

DB_PATH = os.path.expanduser("~/AntiVavilon/data/chords/chords_catalog.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS songs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                artist TEXT NOT NULL,
                tuning TEXT DEFAULT '432 Hz',
                key_tone TEXT DEFAULT 'Am',
                content TEXT NOT NULL,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chord_shapes (
                chord_name TEXT PRIMARY KEY,
                frets TEXT NOT NULL,
                fingers TEXT,
                tuning TEXT DEFAULT 'Standard 432Hz'
            );
        """)
        # Базовые аппликатуры
        base_shapes = [
            ("Am", "x02210", "-02310"),
            ("C", "x32010", "-32010"),
            ("Dm", "xx0231", "--0231"),
            ("E", "022100", "023100"),
            ("Em", "022000", "023000"),
            ("F", "133211", "134211"),
            ("G", "320003", "210003")
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO chord_shapes (chord_name, frets, fingers)
            VALUES (?, ?, ?);
        """, base_shapes)
        conn.commit()
    print("✅ База аккордов и табулатур инициализирована:", DB_PATH)

if __name__ == "__main__":
    init_db()
