#!/data/data/com.termux/files/usr/bin/bash

WORKDIR=$HOME/AntiVavilon
echo "========================================================"
echo "       🚀 AntiVavilon OS // Environment Installer       "
echo "========================================================"

# 1. Обновление репозиториев и установка системных пакетов
echo "[1/4] Установка системных зависимостей Termux..."
pkg update -y
pkg install -y python python-pip git curl jq procps termux-api

# 2. Установка Python-библиотек
echo -e "\n[2/4] Установка Python-модулей..."
pip install --upgrade pip
pip install aiohttp pyrogram tgcrypto

# 3. Проверка и установка Cloudflared
echo -e "\n[3/4] Проверка Cloudflare Tunnel CLI..."
if ! command -v cloudflared >/dev/null 2>&1; then
  echo "[-] cloudflared не найден, установка..."
  pkg install -y cloudflared 2>/dev/null || {
    echo "Скачивание бинарника cloudflared для ARM64..."
    ARCH=$(dpkg --print-architecture)
    if [ "$ARCH" = "aarch64" ]; then
      curl -L -o $PREFIX/bin/cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64
      chmod +x $PREFIX/bin/cloudflared
    fi
  }
else
  echo " [✓] cloudflared уже установлен"
fi

# 4. Создание служебной структуры каталогов и выставление прав
echo -e "\n[4/4] Подготовка файловой структуры и прав..."
mkdir -p "$WORKDIR/logs" "$WORKDIR/pids"
chmod +x "$WORKDIR"/*.sh 2>/dev/null || true

echo -e "\n========================================================"
echo "✅ Окружение AntiVavilon OS успешно развернуто!"
echo "Команды управления:"
echo "  • Запуск:     ~/AntiVavilon/start_permanent.sh"
echo "  • Статус:     ~/AntiVavilon/status.sh"
echo "  • Рестарт:    ~/AntiVavilon/restart.sh"
echo "  • Остановка:  ~/AntiVavilon/stop.sh"
echo "========================================================"
