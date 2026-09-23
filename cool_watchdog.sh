#!/data/data/com.termux/files/usr/bin/bash

# Проверяем, жив ли SSH
if ! pgrep -f "nokey@localhost.run" > /dev/null; then
    nohup ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -i ~/.ssh/id_rsa -R 80:127.0.0.1:9005 nokey@localhost.run > ~/AntiVavilon/tunnel.log 2>&1 &
fi
