import os
import tarfile
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
BACKUP_DIR = os.path.join(BASE_DIR, "backups/fortress")
os.makedirs(BACKUP_DIR, exist_ok=True)

def create_fortress_backup():
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"a18_backup_{now}.tar.gz"
    archive_path = os.path.join(BACKUP_DIR, archive_name)

    files_to_backup = [
        os.path.join(BASE_DIR, "a18_docflow.db"),
        os.path.join(BASE_DIR, ".env"),
        os.path.join(BASE_DIR, "docs/leads/kostanay_b2b_leads.json")
    ]

    with tarfile.open(archive_path, "w:gz") as tar:
        for f in files_to_backup:
            if os.path.exists(f):
                tar.add(f, arcname=os.path.basename(f))

    size_kb = round(os.path.getsize(archive_path) / 1024, 2)
    print(f"🔒 [FORTRESS BACKUP] Архив создан: {archive_name} ({size_kb} KB)")
    return archive_path

if __name__ == "__main__":
    create_fortress_backup()
