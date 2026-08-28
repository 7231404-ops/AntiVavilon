import os, sys, subprocess, json, time, re, requests

BASE_DIR = os.path.expanduser('~/AntiVavilon')
sys.path.insert(0, BASE_DIR)

try:
    from telegram_core import BOT_TOKEN, ADMIN_CHAT_ID
except ImportError:
    BOT_TOKEN, ADMIN_CHAT_ID = None, None

def set_telegram_web_app_url(new_url):
    """Автоматически обновляет кнопку Menu Button (WebApp) у бота"""
    if not BOT_TOKEN:
        return
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/setChatMenuButton"
    menu_button = {
        "type": "web_app",
        "text": "🌐 Web3D Studio",
        "web_app": {"url": f"{new_url}/app"}
    }
    try:
        requests.post(api_url, json={"menu_button": menu_button})
    except Exception:
        pass

def send_tg_msg(text):
    if BOT_TOKEN and ADMIN_CHAT_ID:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, data={'chat_id': ADMIN_CHAT_ID, 'text': text, 'parse_mode': 'Markdown'})

def self_heal():
    # 1. Проверка Радио
    if not subprocess.getoutput("pgrep -f real_radio_player"):
        os.system("pkill -9 -x mpv 2>/dev/null")
        os.system("nohup python3 ~/AntiVavilon/real_radio_player.py > /dev/null 2>&1 &")

    # 2. Проверка и Авто-выпуск Cloudflare
    if not subprocess.getoutput("pgrep -f cloudflared"):
        log_path = os.path.join(BASE_DIR, 'data', 'cloudflared.log')
        os.system(f"nohup cloudflared tunnel --url http://localhost:8080 > {log_path} 2>&1 &")
        time.sleep(6)
        
        if os.path.exists(log_path):
            with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                match = re.findall(r'https://[a-zA-Z0-9-]+\.trycloudflare\.com', content)
                if match:
                    new_url = match[-1]
                    # Синхронизируем WebApp кнопку бота
                    set_telegram_web_app_url(new_url)
                    send_tg_msg(f"🚀 **[A18 OS Tunnel Updated]**\n\n🌐 Свежий адрес WebApp зафиксирован:\n`{new_url}`")

if __name__ == "__main__":
    while True:
        try:
            self_heal()
        except Exception:
            pass
        time.sleep(10)
