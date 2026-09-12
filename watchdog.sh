#!/data/data/com.termux/files/usr/bin/bash
pgrep -f a18_radio_streamer || nohup python3 -u ~/AntiVavilon/a18_radio_streamer.py > ~/AntiVavilon/logs/streamer.log 2>&1 &
pgrep -f ai_gateway || nohup python3 -u ~/AntiVavilon/ai_gateway.py > ~/AntiVavilon/logs/gateway.log 2>&1 &
pgrep -f a18_public_hub || nohup python3 -u ~/AntiVavilon/a18_public_hub.py > ~/AntiVavilon/logs/public_hub.log 2>&1 &
pgrep -f sheriff_controller || nohup python3 -u ~/AntiVavilon/sheriff_controller.py > ~/AntiVavilon/logs/sheriff.log 2>&1 &
pgrep -f localhost.run || nohup ssh -o ServerAliveInterval=30 -R 80:localhost:8888 nokey@localhost.run > ~/AntiVavilon/logs/tunnel.log 2>&1 &
