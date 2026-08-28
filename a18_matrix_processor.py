# -*- coding: utf-8 -*-
import sqlite3
import os
from a18_audit_generator import generate_pdf_text_report

def process_entire_matrix():
    db_path = 'andon_civilian.db'
    
    print("==================================================")
    print("🚀 КОНВЕЙЕР МАТРИЦЫ А18 | АВТО-ГЕНЕРАЦИЯ АУДИТОВ")
    print("==================================================")
    
    if not os.path.exists(db_path):
        print(f"❌ Ошибка: База данных {db_path} не найдена в текущем каталоге.")
        return

    # Подключаемся к Mustang Light
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Извлекаем названия компаний из таблицы (предполагаем стандартную структуру и поле name/title)
    # Если имя таблицы или поля отличается, скрипт подстроится под существующие таблицы
    try:
        # Проверяем структуру таблиц
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        
        target_table = None
        for t in ['companies', 'targets', 'matrix', 'sectors']:
            if t in tables:
                target_table = t
                break
        
        if not target_table:
            # Если специфичной таблицы нет, берем первую попавшуюся не служебную
            non_system_tables = [t for t in tables if not t.startswith('sqlite_')]
            if non_system_tables:
                target_table = non_system_tables[0]
        
        if not target_table:
            print("❌ Ошибка: В СУБД не найдено таблиц с данными.")
            return
            
        # Пытаемся найти текстовое поле названия объекта
        cursor.execute(f"PRAGMA table_info({target_table});")
        columns = [col[1] for col in cursor.fetchall()]
        
        name_col = None
        for c in ['name', 'title', 'company_name', 'object_name']:
            if c in columns:
                name_col = c
                break
        if not name_col:
            name_col = columns[0] # Берем первую колонку по умолчанию
            
        cursor.execute(f"SELECT {name_col} FROM {target_table} LIMIT 7;")
        rows = cursor.fetchall()
        
        if not rows:
            print("🟡 База данных пуста или не содержит текстовых узлов.")
            return

        print(f"📦 Найдено объектов в СУБД: {len(rows)}")
        print("--------------------------------------------------")
        
        for row in rows:
            company_name = str(row[0]).strip()
            if company_name:
                print(f"⚙️ Обработка узла: \"{company_name}\"")
                generate_pdf_text_report(company_name)
                
        print("--------------------------------------------------")
        print("🟢 ВСЕ СТРАТЕГИЧЕСКИЕ ЦЕЛИ ОБРАБОТАНЫ ШТАТНО.")
        print("==================================================")
        
    except Exception as e:
        print(f"❌ Сбой парсинга СУБД: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    process_entire_matrix()
