#!/bin/bash
set -e

echo "=========================================================="
echo " 🛡️  ANTIVAVILON OS: РАЗВЕРТЫВАНИЕ СУВЕРЕННОГО УЗЛА (x86)"
echo "=========================================================="

# 1. Системные пакеты
echo "[1/5] Обновление системы и установка базовых утилит..."
sudo apt update && sudo apt install -y curl git python3 python3-pip python3-venv ufw build-essential

# 2. Установка Node.js (LTS)
echo "[2/5] Установка Node.js LTS..."
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# 3. Настройка окружения Python
echo "[3/5] Подготовка Python-окружения..."
cd ~/AntiVavilon
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install requests pillow

# 4. Установка Node.js шлюза
echo "[4/5] Сборка WhatsApp Headless Gateway..."
cd ~/AntiVavilon/wa_gateway
npm install

# 5. Регистрация служб systemd
echo "[5/5] Настройка системных служб авто-перезапуска..."

# Сервис WhatsApp Gateway
sudo bash -c "cat << 'SERVICETEXT' > /etc/systemd/system/antivavilon-wa.service
[Unit]
Description=AntiVavilon WhatsApp Gateway (Node.js)
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$HOME/AntiVavilon/wa_gateway
ExecStart=/usr/bin/node server.js
Restart=always
RestartSec=5
Environment=NODE_ENV=production

[Install]
WantedBy=multi-user.target
SERVICETEXT"

# Сервис демона аутрича
sudo bash -c "cat << 'SERVICETEXT' > /etc/systemd/system/antivavilon-daemon.service
[Unit]
Description=AntiVavilon Outreach Daemon (Python3)
After=network.target antivavilon-wa.service

[Service]
Type=simple
User=$USER
WorkingDirectory=$HOME/AntiVavilon
ExecStart=$HOME/AntiVavilon/venv/bin/python3 a18_remote_daemon.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
SERVICETEXT"

sudo systemctl daemon-reload
sudo systemctl enable antivavilon-wa.service
sudo systemctl enable antivavilon-daemon.service

echo "=========================================================="
echo " ✅ Развертывание завершено успешно!"
echo " Запуск шлюза:   sudo systemctl start antivavilon-wa"
echo " Запуск демона:  sudo systemctl start antivavilon-daemon"
echo " Статус служб:   systemctl status antivavilon-wa"
echo "=========================================================="
