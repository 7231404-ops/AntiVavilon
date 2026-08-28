import os, sys, requests

BASE_DIR = os.path.expanduser('~/AntiVavilon')
sys.path.insert(0, BASE_DIR)

def get_free_ram():
    try:
        with open('/proc/meminfo', 'r') as f:
            for line in f:
                if 'MemAvailable' in line:
                    return int(line.split()[1]) // 1024
    except Exception:
        return 0

def get_system_health():
    ram = get_free_ram()
    text = (
        f"🖥 **A18 NODE HEALTH CHECK**\n"
        f"🧠 **Free RAM:** {ram} MB\n"
        f"🟢 **Status:** Active & Operational\n"
        f"⚙️ **Snapshot Schedule:** 23:00 Daily"
    )
    return text

if __name__ == "__main__":
    from telegram_core import BOT_TOKEN, ADMIN_CHAT_ID
    if len(sys.argv) > 1 and sys.argv[1] == "ping":
        report = get_system_health()
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, data={'chat_id': ADMIN_CHAT_ID, 'text': report, 'parse_mode': 'Markdown'})
        print("✅ PING отправлен в Telegram!")
