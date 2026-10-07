#!/usr/bin/env python3
import urllib.request, urllib.parse, json, os, datetime

ENV_PATH = os.path.expanduser("~/AntiVavilon/.env")

def load_env(path):
    env = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env

env = load_env(ENV_PATH)
TOKEN = env.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = env.get("TELEGRAM_CHAT_ID")

now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

if not TOKEN or not CHAT_ID:
    print(f"[{now_str}] ❌ Ошибка: переменные TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID не заданы в {ENV_PATH}")
    exit(1)

def get_stats():
    res = {}
    for c in ["kz", "ru", "world", "author"]:
        path = os.path.expanduser(f"~/AntiVavilon/radio/broadcast/music/{c}")
        res[c] = len([f for f in os.listdir(path) if f.endswith(".mp3")]) if os.path.exists(path) else 0
    return res

stats = get_stats()
total = sum(stats.values())

text = f"""📡 ТЕЛЕМЕТРИЯ «РАДИО-102 КОСТАНАЙ» (432 Гц)
⏱ Отметка: {now_str}
📊 Статус: В ЭФИРЕ (Порт 8888)

🎵 Сетка (Всего {total} треков):
🇰🇿 KZ: {stats['kz']} | 🇷🇺 RU: {stats['ru']}
🌍 WORLD: {stats['world']} | 🎙 AUTHOR: {stats['author']}

🎛 Стандарты: 432 Hz, -14 LUFS, джинглы и инфоблоки активны."""

url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
req = urllib.request.Request(url, data=data)

try:
    with urllib.request.urlopen(req) as r:
        if json.loads(r.read().decode()).get("ok"):
            print(f"[{now_str}] ✅ Статус отправлен в Telegram (Всего: {total} треков)")
except Exception as e:
    print(f"[{now_str}] ❌ Ошибка отправки: {e}")
