import os, sys, subprocess, requests, time

BASE_DIR = os.path.expanduser('~/AntiVavilon')
sys.path.insert(0, BASE_DIR)

def check_and_heal():
    healed_events = []

    # 1. Проверка дубликатов MPV
    pids = subprocess.getoutput("pgrep -x mpv").split()
    if len(pids) > 1:
        subprocess.run(["pkill", "-9", "-x", "mpv"], stderr=subprocess.DEVNULL)
        healed_events.append("Устранён дубликат MPV (двойной эфир)")
    elif len(pids) == 0:
        # Если mpv вообще не запущен — пнуть плеер
        subprocess.run(["pkill", "-9", "-f", "real_radio_player"], stderr=subprocess.DEVNULL)
        subprocess.Popen(["nohup", "python3", os.path.join(BASE_DIR, "real_radio_player.py")], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        healed_events.append("Перезапущен упавший эфир радио")

    # 2. Проверка веб-сервера 8080
    web_pids = subprocess.getoutput("pgrep -f web3d_server.py").split()
    if not web_pids:
        subprocess.Popen(["nohup", "python3", os.path.join(BASE_DIR, "web3d_server.py")], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        healed_events.append("Восстановлен 3D/No-Code сервер (8080)")

    # 3. Отправка отчета в Telegram при инцидентах
    if healed_events:
        try:
            from telegram_core import BOT_TOKEN, ADMIN_CHAT_ID
            msg = "🚨 **[A18 AUTO-HEALER WATCHDOG]**\n\n" + "\n".join([f"• {e}" for e in healed_events])
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            requests.post(url, data={'chat_id': ADMIN_CHAT_ID, 'text': msg, 'parse_mode': 'Markdown'}, timeout=5)
        except Exception:
            pass

if __name__ == "__main__":
    check_and_heal()
