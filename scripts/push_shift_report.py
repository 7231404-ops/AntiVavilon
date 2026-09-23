import os, sys, glob, json, urllib.request, urllib.parse

# 1. Читаем токен шерифа или бота управления
token = None
chat_id = None

cfg_paths = [
    os.path.expanduser('~/AntiVavilon/config/bot_config.json'),
    os.path.expanduser('~/AntiVavilon/.env'),
    os.path.expanduser('~/AntiVavilon/sheriff_controller.py')
]

# Ищем chat_id и bot_token в окружении или файлах
for p in cfg_paths:
    if os.path.exists(p):
        try:
            with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                if 'BOT_TOKEN' in content or 'token' in content:
                    for line in content.splitlines():
                        if 'BOT_TOKEN' in line and '=' in line and not token:
                            token = line.split('=', 1)[1].strip().strip('\"\'')
                        if 'ADMIN_ID' in line and '=' in line and not chat_id:
                            chat_id = line.split('=', 1)[1].strip().strip('\"\'')
        except Exception:
            pass

# Если не нашли в .env, пробуем извлечь из sheriff_controller
if not token or not chat_id:
    sc = os.path.expanduser('~/AntiVavilon/sheriff_controller.py')
    if os.path.exists(sc):
        with open(sc, 'r', encoding='utf-8', errors='ignore') as f:
            for l in f:
                if 'BOT_TOKEN' in l and '=' in l and not token:
                    token = l.split('=', 1)[1].strip().strip('\"\'')
                if ('ADMIN_ID' in l or 'MASTER_ID' in l or 'CHAT_ID' in l) and '=' in l and not chat_id:
                    chat_id = l.split('=', 1)[1].strip().strip('\"\'')

# 2. Находим самый свежий отчет смены
reports = glob.glob(os.path.expanduser('~/AntiVavilon/reports/shifts/shift_*.log'))
if not reports:
    sys.exit(0)

latest_report = max(reports, key=os.path.getmtime)
with open(latest_report, 'r', encoding='utf-8') as f:
    text = f.read()

# Вырезаем ключевые факты для емкого Telegram-сообщения
shift_tag = sys.argv[1] if len(sys.argv) > 1 else 'REPORT'
summary = [f"🛡️ <b>СУТОЧНЫЙ ОТЧЕТ A18 // {shift_tag}</b>\n"]

for block in text.split('========================================================'):
    if 'ФАКТ:' in block:
        lines = [l.strip() for l in block.strip().splitlines()]
        for l in lines:
            if l.startswith('ФАКТ:'):
                summary.append("• " + l.replace('ФАКТ:', '').strip())

summary.append(f"\n📁 <i>Файл: {os.path.basename(latest_report)}</i>")
msg_text = "\n".join(summary)

if token and chat_id:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = urllib.parse.urlencode({
        'chat_id': chat_id,
        'text': msg_text[:4000],
        'parse_mode': 'HTML'
    }).encode('utf-8')
    try:
        req = urllib.request.Request(url, data=payload)
        with urllib.request.urlopen(req, timeout=10) as resp:
            print("Отчет успешно отправлен в Telegram.")
    except Exception as e:
        print(f"Ошибка отправки в TG: {e}")
else:
    print("Реквизиты Telegram (токен/chat_id) требуют уточнения, сохранен локально.")
