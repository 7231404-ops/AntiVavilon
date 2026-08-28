# Module: Mesh Network Sync (A18-Mesh)
import os, time, subprocess

def sync_mesh():
    print("📡 Сканирование локальных узлов Mesh сети...")
    # Репликация файлов между узлами через rsync
    cmd = "rsync -avz --delete ~/AntiVavilon/shared/ ~/AntiVavilon/backups_daily/"
    subprocess.run(cmd, shell=True)
    print("✅ Локальная синхронизация завершена.")

if __name__ == "__main__":
    sync_mesh()
