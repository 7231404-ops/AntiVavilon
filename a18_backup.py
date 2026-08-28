# -*- coding: utf-8 -*-
import os
import tarfile
from datetime import datetime

BACKUP_DIR = os.path.expanduser("~/AntiVavilon/backups")
DATA_DIR = os.path.expanduser("~/AntiVavilon")

os.makedirs(BACKUP_DIR, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
archive_name = os.path.join(BACKUP_DIR, f"a18_databases_{timestamp}.tar.gz")

db_files = ["data/mustang_depot.db", "a18_leads.db", "data/a18_events.db"]

with tarfile.open(archive_name, "w:gz") as tar:
    for db in db_files:
        full_path = os.path.join(DATA_DIR, db)
        if os.path.exists(full_path):
            tar.add(full_path, arcname=os.path.basename(db))
            print(f"📦 Запакован: {db}")

print(f"🟢 Архив успешно создан: {archive_name}")
