# -*- coding: utf-8 -*-
import sqlite3
import sys
from datetime import datetime

DB_PATH = 'andon_civilian.db'

def resolve_issue(sector_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Проверяем, есть ли авария на объекте
    cursor.execute("SELECT name, status, hazard_level FROM sectors WHERE id = ?", (sector_id,))
    row = cursor.fetchone()
    
    if not row:
        print("[🔴 ОШИБКА] Сектор с таким ID не найден в матрице.")
        conn.close()
        return
        
    if row[2] == 0:
        print(f"[🟢 ЛАД] {row[0]} уже находится в рабочем состоянии. Вмешательство не требуется.")
        conn.close()
        return

    # Проводим ликвидацию аварии: возвращаем статус 'В ЛАДУ' и сбрасываем hazard_level в 0
    now_str = datetime.now().strftime('%H:%M:%S')
    cursor.execute("UPDATE sectors SET status = 'В ЛАДУ', hazard_level = 0 WHERE id = ?", (sector_id,))
    conn.commit()
    conn.close()
    
    print(f"\n✅ [ЛИКВИДАЦИЯ СБОЯ] {row[0]}")
    print(f"⏱️ Время фиксации устранения: {now_str}")
    print("🟢 Контур успешно переведен в режим стабильного функционирования.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        resolve_issue(int(sys.argv[1]))
    else:
        print("[⚠️] Укажите ID сектора для устранения сбоя. Пример: python andon_resolver.py 1")
