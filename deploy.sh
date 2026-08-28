#!/usr/bin/env bash
# Скрипт автоматического переноса и развертывания ядра A18 на Hetzner

SYNC_DIR="$HOME/AntiVavilon/sync_pack"
TARGET_HOST="a18-node"
REMOTE_DIR="/opt/AntiVavilon"

# Поиск последнего созданного слепка ядра
LATEST_ARCHIVE=$(ls -t "$SYNC_DIR"/*.tar.gz 2>/dev/null | head -n 1)

if [ -z "$LATEST_ARCHIVE" ]; then
    echo "❌ Ошибка: В директории $SYNC_DIR не найдено архивов для отправки."
    exit 1
fi

ARCHIVE_NAME=$(basename "$LATEST_ARCHIVE")

echo "=========================================================="
echo "🌀 ЗАПУСК ТРАНСПОРТНОГО МОСТА: Termux -> Hetzner"
echo "=========================================================="
echo "📦 Архив к отправке: $ARCHIVE_NAME"

# 1. Проверка связи с удаленной нодой
echo "[+] Тестирование защищенного канала..."
if ! ssh -q -o ConnectTimeout=5 "$TARGET_HOST" exit; then
    echo "❌ Ошибка: Не удалось подключиться к $TARGET_HOST. Проверьте IP и статус сервера."
    exit 1
fi

# 2. Отправка архива
echo "[+] Передача слепка ядра на удаленный сервер..."
scp "$LATEST_ARCHIVE" "$TARGET_HOST:/tmp/"

# 3. Развертывание на сервере
echo "[+] Развертывание и кристаллизация кода на Hetzner..."
ssh "$TARGET_HOST" << EOF
    # Создание рабочей директории, если она отсутствует
    mkdir -p "$REMOTE_DIR"

    # Распаковка с очисткой старых файлов
    tar -xzf "/tmp/$ARCHIVE_NAME" -C "$REMOTE_DIR" --strip-components=1

    # Очистка временного архива на сервере
    rm -f "/tmp/$ARCHIVE_NAME"

    echo "✅ Ядро A18 успешно развернуто на стороне сервера."
EOF

echo "=========================================================="
echo "🎉 ДЕПЛОЙ ЗАВЕРШЕН УСПЕШНО"
echo "=========================================================="
