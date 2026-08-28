import os
import shutil
import tarfile
from datetime import datetime

def create_backup():
    backup_dir = os.path.expanduser("~/storage/downloads")
    if not os.path.exists(backup_dir):
        backup_dir = "backups"
    os.makedirs(backup_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = os.path.join(backup_dir, f"a18_backup_{timestamp}.tar.gz")

    files_to_backup = ["mustang_depot.db", ".env", "media/output/system_passport_a18.json"]
    
    with tarfile.open(archive_name, "w:gz") as tar:
        for file in files_to_backup:
            if os.path.exists(file):
                tar.add(file)
                print(f"[Backup] Добавлен файл: {file}")

    print(f"[Backup] ✅ Резервный архив создан: {archive_name}")

if __name__ == "__main__":
    create_backup()
