#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
SRC_CERT="$BASE_DIR/assets/certificates/certificate_engineer_sovereign.html"
WEB_DIR="$BASE_DIR/web"
DEST_LINK="$WEB_DIR/certificate.html"
PORT=8085

echo "[*] Старт деплоя Сертификата Суверенной Стабильности..."

# 1. Проверка исходного файла
if [ ! -f "$SRC_CERT" ]; then
    echo "[-] Ошибка: Исходный файл $SRC_CERT не найден!" >&2
    exit 1
fi

# 2. Создание директории и безопасная линковка
mkdir -p "$WEB_DIR"
ln -sf "$SRC_CERT" "$DEST_LINK"

# 3. Валидация симлинка
if [ -L "$DEST_LINK" ] && [ -e "$DEST_LINK" ]; then
    echo "[+] Симлинк успешно верифицирован:"
    ls -la "$DEST_LINK"
else
    echo "[-] Ошибка: Симлинк битый или указывает в пустоту!" >&2
    exit 1
fi

# 4. Проверка HTTP отдачи
echo "[*] Тестирование отдачи через шлюз на порту $PORT..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:$PORT/certificate.html" 2>/dev/null || echo "FAIL")

if [ "$HTTP_CODE" = "200" ]; then
    echo "[+] Веб-сервер отдал HTTP 200 OK."
else
    echo "[!] Предупреждение: Сервер на порту $PORT вернул $HTTP_CODE (проверьте docroot или ручной запуск)."
fi

# 5. Открытие в браузере Android
echo "[*] Открытие сертификата..."
if command -v termux-open-url >/dev/null 2>&1 && [ "$HTTP_CODE" = "200" ]; then
    termux-open-url "http://127.0.0.1:$PORT/certificate.html"
elif command -v termux-open >/dev/null 2>&1; then
    termux-open "$DEST_LINK"
else
    echo "[i] URL для просмотра: http://127.0.0.1:$PORT/certificate.html"
fi

echo "[+] Деплой завершён штатно."
