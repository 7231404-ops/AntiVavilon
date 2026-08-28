import os
import glob
import shutil

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DOWNLOAD_DIR = os.path.expanduser("~/storage/downloads")
SDCARD_DIR = "/sdcard/Download"

os.makedirs(DOWNLOAD_DIR, exist_ok=True)
if os.path.exists("/sdcard"):
    os.makedirs(SDCARD_DIR, exist_ok=True)

videos = glob.glob(os.path.join(BASE_DIR, "media/output/*.mp4"))

print("\n=======================================================")
print("🎬 [A18 Media Export] Экспорт видеороликов в Галерею...")
print("=======================================================\n")

exported = 0
for v in sorted(videos):
    name = os.path.basename(v)
    size_mb = os.path.getsize(v) / (1024 * 1024)
    try:
        shutil.copy2(v, os.path.join(DOWNLOAD_DIR, name))
        if os.path.exists(SDCARD_DIR):
            shutil.copy2(v, os.path.join(SDCARD_DIR, name))
        print(f"• Экспортирован в Галерею: {name} ({size_mb:.2f} МБ)")
        exported += 1
    except Exception as e:
        print(f"❌ Ошибка экспорта {name}: {e}")

print(f"\n✅ Всего экспортировано в телефон: {exported} видеопостов 1080x1080.")
print("👉 Ролики доступны прямо в вашей Галерее и в приложении YouTube / TikTok!\n")

if __name__ == "__main__":
    pass
