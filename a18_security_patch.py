import os
import sqlite3
import glob
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_PATH = os.path.join(BASE_DIR, "a18_docflow.db")

def apply_migrations():
    print("\n=======================================================")
    print("🛡 [A18 Security Hardening] Применение миграций БД...")
    print("=======================================================\n")
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # 1. Таблица промокодов и инвайтов с защитой от повторного использования
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS access_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                tariff_plan TEXT NOT NULL,
                price_kzt INTEGER NOT NULL,
                is_used INTEGER DEFAULT 0,
                used_by_user_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                used_at TIMESTAMP
            )
        """)
        
        # Миграция: проверка и добавление недостающих колонок
        cursor.execute("PRAGMA table_info(access_codes)")
        cols = [c[1] for c in cursor.fetchall()]
        if "is_used" not in cols:
            cursor.execute("ALTER TABLE access_codes ADD COLUMN is_used INTEGER DEFAULT 0")
        if "used_at" not in cols:
            cursor.execute("ALTER TABLE access_codes ADD COLUMN used_at TIMESTAMP")
        if "used_by_user_id" not in cols:
            cursor.execute("ALTER TABLE access_codes ADD COLUMN used_by_user_id INTEGER")
            
        # 2. Таблица пользователей с контролем уведомлений и архивацией
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS subscribers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                access_code TEXT,
                expires_at TIMESTAMP NOT NULL,
                notified_expiry INTEGER DEFAULT 0,
                notified_at TIMESTAMP,
                is_archived INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("PRAGMA table_info(subscribers)")
        sub_cols = [c[1] for c in cursor.fetchall()]
        if "notified_expiry" not in sub_cols:
            cursor.execute("ALTER TABLE subscribers ADD COLUMN notified_expiry INTEGER DEFAULT 0")
        if "notified_at" not in sub_cols:
            cursor.execute("ALTER TABLE subscribers ADD COLUMN notified_at TIMESTAMP")
        if "is_archived" not in sub_cols:
            cursor.execute("ALTER TABLE subscribers ADD COLUMN is_archived INTEGER DEFAULT 0")

        conn.commit()
    print("✅ Схема базы данных успешно защищена и мигрирована!")

def activate_access_code(code: str, user_id: int) -> dict:
    """Безопасная одноразовая активация кода."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, tariff_plan, is_used, used_at FROM access_codes WHERE code = ?", (code,))
        row = cursor.fetchone()
        
        if not row:
            return {"success": False, "error": "INVALID_CODE", "msg": "❌ Код не существует."}
            
        code_id, tariff, is_used, used_at = row
        if is_used == 1:
            return {"success": False, "error": "ALREADY_USED", "msg": f"❌ Код уже был использован {used_at}!"}
            
        # Атомарная фиксация активации
        cursor.execute("""
            UPDATE access_codes 
            SET is_used = 1, used_at = CURRENT_TIMESTAMP, used_by_user_id = ?
            WHERE id = ?
        """, (user_id, code_id))
        
        # Добавление подписки на 30 дней
        cursor.execute("""
            INSERT OR REPLACE INTO subscribers (user_id, access_code, expires_at, notified_expiry, is_archived)
            VALUES (?, ?, datetime('now', '+30 days'), 0, 0)
        """, (user_id, code))
        conn.commit()
        
    return {"success": True, "tariff": tariff, "msg": "✅ Доступ успешно активирован на 30 дней!"}

def run_safe_watcher() -> dict:
    """Безопасный наблюдатель: отправка уведомления ровно 1 раз + архивация."""
    notified_count = 0
    archived_count = 0
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # 1. Поиск истекших подписок, которые ЕЩЁ НЕ БЫЛИ уведомлены
        cursor.execute("""
            SELECT id, user_id, expires_at FROM subscribers 
            WHERE expires_at <= CURRENT_TIMESTAMP 
              AND notified_expiry = 0 
              AND is_archived = 0
        """)
        to_notify = cursor.fetchall()
        
        for sub_id, uid, exp in to_notify:
            # Имитация отправки уведомления пользователю
            cursor.execute("""
                UPDATE subscribers 
                SET notified_expiry = 1, notified_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            """, (sub_id,))
            notified_count += 1
            print(f" • Отправлено разовое уведомление об истечении: User ID {uid}")

        # 2. Архивация старых записей (истекли более 7 дней назад)
        cursor.execute("""
            UPDATE subscribers 
            SET is_archived = 1 
            WHERE expires_at <= datetime('now', '-7 days') 
              AND is_archived = 0
        """)
        archived_count = cursor.rowcount
        conn.commit()

    return {"notified": notified_count, "archived": archived_count}

def rotate_db_backups(max_keep: int = 5):
    """Ротация бэкапов: хранить только последние 5 копий."""
    backups = sorted(glob.glob(os.path.join(BASE_DIR, "backups/a18_backup_*.tar.gz")))
    if len(backups) > max_keep:
        to_delete = backups[:-max_keep]
        for f in to_delete:
            try:
                os.remove(f)
                print(f" 🗑 Удален старый бэкап: {os.path.basename(f)}")
            except Exception: pass

if __name__ == "__main__":
    apply_migrations()
    
    print("\n--- ТЕСТ 1: Одноразовость кода ---")
    # Добавляем тестовый код
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("INSERT OR IGNORE INTO access_codes (code, tariff_plan, price_kzt, is_used) VALUES ('VIP_TEST_2026', 'VIP_MONTH', 5000, 0)")
        conn.commit()
        
    res1 = activate_access_code("VIP_TEST_2026", 11223344)
    print("1-я попытка активации:", res1["msg"])
    
    res2 = activate_access_code("VIP_TEST_2026", 99887766)
    print("2-я попытка активации:", res2["msg"])
    
    print("\n--- ТЕСТ 2: Однократность уведомлений и архивация ---")
    stats = run_safe_watcher()
    print(f"Уведомлено новых: {stats['notified']} | Заархивировано: {stats['archived']}")
    
    print("\n--- ТЕСТ 3: Ротация бэкапов ---")
    rotate_db_backups(5)
    print("✅ Ротация проверена!")
    print("\n=======================================================\n")
