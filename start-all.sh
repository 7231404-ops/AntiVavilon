#!/data/data/com.termux/files/usr/bin/bash
source ~/.a18_env
bash ~/AntiVavilon/start_mesh_core.sh
echo "=== A18 START ALL ==="
pkill -f ai_gateway.py; pkill -f a18_control_plane.py; pkill -f a18_telegram_bot.py
sleep 1
nohup python3 -u ~/AntiVavilon/ai_gateway.py > ~/gateway.log 2>&1 &
nohup python3 -u ~/AntiVavilon/a18_control_plane.py > ~/control.log 2>&1 &
nohup python3 -u ~/AntiVavilon/a18_telegram_bot.py > ~/tg.log 2>&1 &
sleep 3
echo "--- gateway ---"; curl -s http://127.0.0.1:9005/api/status | head -c 100
echo ""; echo "--- control ---"; curl -s http://127.0.0.1:9006/api/control/status
echo ""; echo "--- telegram ---"; tail -2 ~/tg.log
echo ""; echo "=== ALL ONLINE ==="
echo "TG: /status /balance"
echo "Web: http://127.0.0.1:9006/  and /admin"
echo "Evidence: ~/AntiVavilon/evidence_real_v5.1.1.json"
