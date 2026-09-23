#!/data/data/com.termux/files/usr/bin/bash
while true; do
    if ! pgrep -x "icecast" > /dev/null; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] ⚠️ Icecast перезапуск..." >> ~/AntiVavilon/logs/watchdog.log
        icecast -b -c /data/data/com.termux/files/home/AntiVavilon/icecast.xml
        sleep 2
    fi

    if ! pgrep -f "streamer.sh" > /dev/null; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] ⚠️ Стример перезапуск..." >> ~/AntiVavilon/logs/watchdog.log
        nohup /data/data/com.termux/files/home/AntiVavilon/streamer.sh > ~/AntiVavilon/logs/streamer.log 2>&1 &
    fi
    sleep 15
done
