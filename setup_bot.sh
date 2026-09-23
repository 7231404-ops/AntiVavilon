#!/data/data/com.termux/files/usr/bin/bash

echo "=== НАСТРОЙКА TELEGRAM-БОТА ANTIVAVILON ==="
read -p "Вставьте ваш ТОКЕН от BotFather: " TOKEN_INPUT
read -p "Вставьте ваш числовой TELEGRAM ID: " ID_INPUT

# Проверка корректности ввода
if [[ -z "$TOKEN_INPUT" || ! "$ID_INPUT" =~ ^[0-9]+$ ]]; then
  echo "❌ Ошибка: Введен неверный токен или ID не является числом!"
  exit 1
fi

# Очистка и сохранение
sed -i '/TELEGRAM_BOT_TOKEN/d' ~/.bashrc
sed -i '/TELEGRAM_ADMIN_ID/d' ~/.bashrc

export TELEGRAM_BOT_TOKEN="$TOKEN_INPUT"
export TELEGRAM_ADMIN_ID="$ID_INPUT"

echo "export TELEGRAM_BOT_TOKEN=\"$TOKEN_INPUT\"" >> ~/.bashrc
echo "export TELEGRAM_ADMIN_ID=\"$ID_INPUT\"" >> ~/.bashrc

echo "✅ Ключи сохранены! Запускаем бота..."
python3 ~/AntiVavilon/tg_bot.py
