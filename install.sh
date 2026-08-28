#!/bin/bash
echo "🚀 Установка AntiVavilon Box на ваш Android..."
pkg update -y && pkg install python sqlite cronie -y
pip install requests
mkdir -p ~/AntiVavilon/data
echo "✅ Зависимости установлены."
echo "🟢 Система AntiVavilon готова к работе!"
