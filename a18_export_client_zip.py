import os
import zipfile
import hashlib
from datetime import datetime

DELIVERY_DIR = "delivery/A18_EXECUTIVE_PACK_2026"
TARGET_DIR = os.path.expanduser("~/storage/downloads")
if not os.path.exists(TARGET_DIR):
    TARGET_DIR = "delivery"

ZIP_NAME = os.path.join(TARGET_DIR, "A18_EXECUTIVE_PACK_KOSTANAY_2026.zip")

def build_client_zip():
    print("\n📦 [A18 Packager] Сборка официального клиентского ZIP-пакета...")
    
    # 1. Генерация файла контрольных сумм
    sums_path = os.path.join(DELIVERY_DIR, "SHA256SUMS.txt")
    with open(sums_path, "w", encoding="utf-8") as sum_file:
        for root, _, files in os.walk(DELIVERY_DIR):
            for file in sorted(files):
                if file != "SHA256SUMS.txt":
                    full_path = os.path.join(root, file)
                    with open(full_path, "rb") as f:
                        h = hashlib.sha256(f.read()).hexdigest()
                    sum_file.write(f"{h}  {file}\n")
    
    # 2. Создание ZIP-архива
    with zipfile.ZipFile(ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(DELIVERY_DIR):
            for file in sorted(files):
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, DELIVERY_DIR)
                z.write(full_path, rel_path)
                print(f"• Добавлен: {rel_path}")

    print(f"\n✅ Официальный клиентский архив готов к отправке:")
    print(f"👉 {ZIP_NAME}\n")

if __name__ == "__main__":
    build_client_zip()
