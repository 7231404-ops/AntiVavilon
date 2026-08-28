#!/data/data/com.termux/files/usr/bin/env python3
import sys
import shutil

def main():
    if len(sys.argv) < 2:
        print("Использование: python update_qr.py 77785604142")
        sys.exit(1)
    
    new_number = sys.argv[1]
    html_file = "loyalty_qr_v2.html"
    download_path = "/sdcard/Download/loyalty_qr_v2.html"

    with open(html_file, "r", encoding="utf-8") as f:
        content = f.read()

    content = content.replace("77071234567", new_number)

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(content)

    shutil.copy(html_file, download_path)
    print("✅ Готово! Номер", new_number, "вставлен и файл скопирован.")

if __name__ == "__main__":
    main()
