# -*- coding: utf-8 -*-
import os
import tarfile
from datetime import datetime

def create_sovereign_backup():
    backup_dir = os.path.expanduser('~')
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    archive_name = os.path.join(backup_dir, f"fortress_a18_{date_str}.tar.gz")
    
    # Полный верифицированный список всех наработок контура
    core_files = [
        'andon_civilian.db', 'andon_control_light.py', 'andon_resolver.py', 
        'andon_bot_worker.py', 'a18_bukvica_weight.py', 'a18_audit_generator.py', 
        'a18_heartbeat.py', 'control_report.txt', 'index.html', 'a18_test_suite.py',
        'a18_fortress.py'
    ]
    
    existing_files = [f for f in core_files if os.path.exists(f)]
    
    print("==================================================")
    print("🔒 СИСТЕМА ЖИВУЧЕСТИ А18 | ПОЛНАЯ АРХИВАЦИЯ")
    print("==================================================")

    with tarfile.open(archive_name, "w:gz") as tar:
        for file in existing_files:
            tar.add(file)
            print(f"📦 Запечатан в крепость: {file}")
            
    print("--------------------------------------------------")
    print(f"🟢 ПОЛНЫЙ ЦЕНТРАЛЬНЫЙ БЭКАП СОЗДАН.")
    print(f"📁 Путь к архиву: {archive_name}")
    print("==================================================")
    
    # Мгновенно дублируем во внешнюю память смартфона
    ext_dir = "/sdcard/AntiVavilon_Backups"
    os.makedirs(ext_dir, exist_ok=True)
    ext_path = os.path.join(ext_dir, f"fortress_a18_{date_str}.tar.gz")
    import shutil
    shutil.copy(archive_name, ext_path)
    print(f"💾 Копия успешно выведена на внешний рубеж: {ext_path}")

if __name__ == "__main__":
    create_sovereign_backup()
