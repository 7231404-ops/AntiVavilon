#!/usr/bin/env python3
import os
import json
import gzip
import shutil
import socket
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")
BACKUP_DIR = os.path.join(BASE_DIR, ".backups")
LOG_DIR = os.path.join(BASE_DIR, "logs")

def heal_registry():
    """Проверка целостности JSON и автовосстановление из бэкапа при сбое"""
    is_corrupted = False
    if not os.path.exists(REPORT_FILE) or os.path.getsize(REPORT_FILE) == 0:
        is_corrupted = True
    else:
        try:
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data.get("facts"), list) or not isinstance(data.get("loss_zones"), list):
                    is_corrupted = True
        except Exception:
            is_corrupted = True

    if is_corrupted:
        print("[HEALER] ⚠️ Обнаружено повреждение реестра evidence_report.json! Запуск автолечения...")
        if os.path.exists(BACKUP_DIR):
            backups = sorted([f for f in os.listdir(BACKUP_DIR) if f.startswith("evidence_") and f.endswith(".json.gz")])
            if backups:
                latest = os.path.join(BACKUP_DIR, backups[-1])
                print(f"[HEALER] 🔄 Восстановление из резервного снапшота: {backups[-1]}")
                with gzip.open(latest, "rb") as f_in:
                    with open(REPORT_FILE, "wb") as f_out:
                        shutil.copyfileobj(f_in, f_out)
                print("[HEALER] ✅ Реестр успешно исцелен и восстановлен.")
                return True
        print("[HEALER] ❌ Бэкапы не найдены, создание чистого каркаса базы...")
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            json.dump({"facts": [], "loss_zones": [], "meta": {"healed": True}}, f, indent=2)
    return False

def heal_socket(port=8085):
    """Сброс зависших сокетов при недоступности порта"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        if s.connect_ex(("127.0.0.1", port)) != 0:
            # Порт закрыт — проверяем, не висит ли процесс в полумертвом состоянии
            try:
                subprocess.run(f"fuser -k -n tcp {port} >/dev/null 2>&1", shell=True)
            except Exception:
                pass

def rotate_heavy_logs():
    """Защита от переполнения памяти Android: ротация логов крупнее 2 МБ"""
    if os.path.exists(LOG_DIR):
        for log_name in os.listdir(LOG_DIR):
            p = os.path.join(LOG_DIR, log_name)
            if os.path.isfile(p) and os.path.getsize(p) > 2 * 1024 * 1024:
                with open(p, "w") as f:
                    f.write(f"[ROTATION] Журнал очищен автохилером по превышению лимита 2МБ\n")

if __name__ == "__main__":
    heal_registry()
    heal_socket(8085)
    rotate_heavy_logs()
