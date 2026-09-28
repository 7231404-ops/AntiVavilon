import os, sys, glob, json, urllib.request, urllib.parse
from pathlib import Path

# 1. Читаем токен шерифа или бота управления
token = None
chat_id = "1853566764"

# Приоритет 1: боевой контроллер шерифа
try:
    sys.path.insert(0, os.path.expanduser('~/AntiVavilon'))
    import sheriff_controller
    if getattr(sheriff_controller, 'BOT_TOKEN', None) and 'HERE' not in sheriff_controller.BOT_TOKEN:
        token = sheriff_controller.BOT_TOKEN
    if getattr(sheriff_controller, 'ADMIN_CHAT_ID', None):
        chat_id = str(sheriff_controller.ADMIN_CHAT_ID)
except Exception:
    pass

# Приоритет 2: переменные окружения и .env
if not token:
    env_file = os.path.expanduser('~/AntiVavilon/.env')
    if os.path.exists(env_file):
        with open(env_file, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line = line.strip()
                if (line.startswith('TELEGRAM_BOT_TOKEN=') or line.startswith('BOT_TOKEN=')) and not token:
                    val = line.split('=', 1)[1].strip('"\'')
                    if 'HERE' not in val and len(val) > 20:
                        token = val
                if (line.startswith('ADMIN_ID=') or line.startswith('CHAT_ID=')) and not chat_id:
                    chat_id = line.split('=', 1)[1].strip('"\'')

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
        for i, l in enumerate(lines):
            if l == 'ФАКТ:' and i + 1 < len(lines) and lines[i+1]:
                summary.append("• " + lines[i+1])
            elif l.startswith('ФАКТ:') and len(l) > 5:
                summary.append("• " + l.replace('ФАКТ:', '').strip())

# Сверка целостности расчетов TCH20
try:
    tch20_path = os.path.expanduser('~/AntiVavilon/tch20_v2')
    if tch20_path not in sys.path:
        sys.path.insert(0, tch20_path)
    from core.recovery_worker import run_reconciliation
    tch20_acts = os.path.expanduser('~/AntiVavilon/tch20_v2/evidence/acts')
    recon = run_reconciliation(acts_dir=Path(tch20_acts))
    if recon['healed_count'] == 0:
        summary.append("⚖️ TCH20 Settlement: <b>CLEAN (0 gaps)</b>")
    else:
        summary.append(f"🚨 TCH20 Settlement: <b>HEALED ({recon['healed_count']} orders restored)</b>")
except Exception as _e:
    summary.append(f"⚠️ TCH20 Settlement Check: <i>{_e}</i>")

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
