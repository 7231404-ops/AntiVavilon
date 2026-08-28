# -*- coding: utf-8 -*-
import sqlite3

def init_civilian_db():
    # Создаем базу данных прямо в локальной директории
    conn = sqlite3.connect('andon_civilian.db')
    cursor = conn.cursor()
    
    # Таблица объектов контроля (квартиры дома или цеха пекарни)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sectors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            status TEXT DEFAULT 'В ЛАДУ',
            hazard_level INTEGER DEFAULT 0
        )
    ''')
    
    # Наполняем стартовую матрицу
    initial_sectors = [
        ('Подъезд 1 (Элеваторный узел)',),
        ('Подъезд 2 (Электрощитовая)',),
        ('Пекарня (Основной цех)',)
    ]
    
    cursor.executemany("INSERT INTO sectors (name) VALUES (?)", initial_sectors)
    conn.commit()
    print("[🟢 А18] Локальная база Andon успешно развернута!")
    conn.close()

if __name__ == "__main__":
    init_civilian_db()
