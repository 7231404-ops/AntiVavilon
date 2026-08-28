import os
import sqlite3

REQUIRED_DIRS = ["core", "modules", "media/output", "media/video", "media/images", "backups"]
REQUIRED_FILES = ["run_a18_live.py", "a18_closed_loop.py"]

def run_health_audit() -> bool:
    print("[HealthAuditor] Проверка целостности ноды A18...")
    
    # 1. Проверка и воссоздание директорий
    for d in REQUIRED_DIRS:
        if not os.path.exists(d):
            os.makedirs(d, exist_ok=True)
            print(f"[HealthAuditor] Восстановлена директория: {d}")

    # 2. Проверка критических файлов
    missing = [f for f in REQUIRED_FILES if not os.path.exists(f)]
    if missing:
        print(f"[HealthAuditor Warning] Отсутствуют файлы: {missing}")
        return False

    print("[HealthAuditor] ✅ Целостность ноды подтверждена.")
    return True

if __name__ == "__main__":
    run_health_audit()
