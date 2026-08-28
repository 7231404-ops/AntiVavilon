import os
import glob

BASE_DIR = os.path.expanduser("~/AntiVavilon")
MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

def rotate_logs():
    log_files = glob.glob(os.path.join(BASE_DIR, "*.log")) + glob.glob(os.path.join(BASE_DIR, "logs/**/*.log"), recursive=True)
    rotated_count = 0
    for lf in log_files:
        try:
            if os.path.exists(lf) and os.path.getsize(lf) > MAX_SIZE_BYTES:
                # Оставляем последние 500 строк
                with open(lf, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()
                with open(lf, "w", encoding="utf-8") as f:
                    f.writelines(lines[-500:])
                rotated_count += 1
        except Exception:
            pass
    return rotated_count

if __name__ == "__main__":
    count = rotate_logs()
    print(f"🧹 Ротация завершена. Обработано лог-файлов: {count}")
