#!/bin/bash
BASE="$HOME/AntiVavilon"
SNAPSHOT_PATH="$HOME/a18_code_snapshot.tar.gz"

cd "$BASE" || exit 1

echo "📦 Упаковка исходного кода A18..."
find . -maxdepth 3 \( -name "*.py" -o -name "*.sh" -o -name "*.sql" -o -name "*.yml" -o -name "*.json" -o -name "*.env" \) \
  ! -path "*/.*" ! -path "*/venv/*" ! -path "*/__pycache__/*" | \
  tar -czf "$SNAPSHOT_PATH" -T - 2>/dev/null

echo "💾 Отправка архива в Telegram..."
python3 -c "
import os, requests, sys
sys.path.insert(0, '$BASE')

try:
    from auto_backup_tg import send_db_backup
    from telegram_core import BOT_TOKEN, ADMIN_CHAT_ID
    token = BOT_TOKEN
    chat_id = ADMIN_CHAT_ID
except Exception:
    import re
    with open('$BASE/telegram_core.py', 'r', encoding='utf-8') as f:
        text = f.read()
        token = re.search(r'[\'\"]([0-9]{8,11}:[A-Za-z0-9_-]{35})[\'\"]', text).group(1)
        chat_id = '5725109693'

url = f'https://api.telegram.org/bot{token}/sendDocument'
with open('$SNAPSHOT_PATH', 'rb') as doc:
    res = requests.post(
        url,
        data={'chat_id': str(chat_id), 'caption': '🛡 **A18 LIGHT CODE SNAPSHOT**\n_Аварийная копия кода и конфигураций._', 'parse_mode': 'Markdown'},
        files={'document': doc}
    )
    if res.status_code == 200:
        print('✅ СНИМОК КОДА УСПЕШНО ДОСТАВЛЕН В TELEGRAM!')
    else:
        print(f'❌ Ошибка Telegram API: {res.text}')
"

rm -f "$SNAPSHOT_PATH"
