#!/data/data/com.termux/files/usr/bin/bash
set -e

ENV_FILE="/data/data/com.termux/files/home/AntiVavilon/.control_channel.env"
if [ ! -f "$ENV_FILE" ]; then
    echo "❌ Ошибка: файл окружения $ENV_FILE не найден."
    exit 1
fi

set -a
. "$ENV_FILE"
set +a

if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ -z "$TELEGRAM_CHAT_ID" ]; then
    echo "❌ Ошибка: TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID не заданы в .control_channel.env"
    exit 1
fi

cd /data/data/com.termux/files/home/AntiVavilon
export PATH="/data/data/com.termux/files/usr/bin:$PATH"

TOKEN="$TELEGRAM_BOT_TOKEN"
CHAT_ID="$TELEGRAM_CHAT_ID"
DATE_STR=$(date +"%d.%m.%Y %H:%M")

python3 -c "
import json
import os
import time
import urllib.request
import urllib.parse
import subprocess
import a18_tg_media

try:
    rep = json.load(open('evidence_report.json'))
    facts = len(rep.get('facts', []))
    latest_hash = rep.get('integrity', {}).get('latest_hash', '0'*64)[:16]
except Exception:
    facts = 0
    latest_hash = 'N/A'

caption = (
    f'📊 РЕГЛАМЕНТНЫЙ ОТЧЕТ УЗЛА А18.SYSTEMS\n'
    f'📍 ТЧ-20 ст. Костанай | { \"$DATE_STR\" }\n'
    '---------------------------------------\n'
    f'• Инцидентов в реестре: {facts} (EV-010)\n'
    '• Предотвращенный ущерб: 133,676.80 KZT\n'
    '• Фонд Казны A18 (15%): 20,051.52 KZT\n'
    f'• Корень цепи SHA-256: {latest_hash}...\n'
    '• Юридических актов: 8 (вкл. ACT-EV-010)\n'
    '---------------------------------------\n'
    '🛡 Узел на боевом дежурстве.'
)

video_target = 'evidence_video.mp4'

if os.path.exists(video_target):
    try:
        a18_tg_media.send_video('$TOKEN', '$CHAT_ID', video_target, caption=caption)
        print('✓ Регламентный медиа-отчет успешно передан в контур.')
    except Exception as e:
        print(f'⚠️ Ошибка a18_tg_media.send_video: {e}')
else:
    url = f'https://api.telegram.org/bot$TOKEN/sendMessage'
    payload = json.dumps({'chat_id': '$CHAT_ID', 'text': caption}).encode('utf-8')
    delivered = False

    for attempt in range(3):
        try:
            req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=35) as resp:
                if resp.status == 200:
                    print('✓ Регламентный текстовый отчет успешно передан в контур контроля.')
                    delivered = True
                    break
        except Exception as e:
            time.sleep(2)

    if not delivered:
        # Резервный шлюз через curl (обходит блокировки и таймауты сокетов Python)
        res = subprocess.run([
            'curl', '-s', '-X', 'POST',
            url,
            '-H', 'Content-Type: application/json',
            '-d', payload.decode('utf-8')
        ], capture_output=True, text=True)
        if '\"ok\":true' in res.stdout:
            print('✓ Регламентный отчет доставлен через резервный сетевой шлюз curl.')
        else:
            print(f'⚠️ Сбой доставки отчета через оба канала: {res.stdout[:200]}')
"
