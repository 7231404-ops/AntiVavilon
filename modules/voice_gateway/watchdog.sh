#!/data/data/com.termux/files/usr/bin/bash
echo "[*] A18 Voice Watchdog запущен в фоновом режиме..."
echo "[*] Мониторинг входящих артефактов в папке ~/AntiVavilon/incoming..."

mkdir -p ~/AntiVavilon/incoming ~/AntiVavilon/processed

while true; do
    for file in ~/AntiVavilon/incoming/*; do
        if [ -f "$file" ]; then
            echo "[+] Обнаружен новый файл: $file"
            # Логирование фиксации входящего пакета
            mv "$file" ~/AntiVavilon/processed/
            echo "[✓] Файл обработан и перемещен в ~/AntiVavilon/processed/"
        fi
    done
    sleep 5
done
