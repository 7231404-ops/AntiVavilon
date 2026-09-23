import os
import glob
import re
import subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon')
PLAYLIST_DIR = os.path.join(BASE_DIR, 'media/playlist')

# Идентификаторы
ADMIN_ID = "1853566764"
VIP_CHANNEL_ID = "-1002485930129"
TOKEN = ""

# Извлекаем рабочий токен
bot_script = os.path.join(BASE_DIR, 'a18_admin_bot.py')
if os.path.exists(bot_script):
    with open(bot_script, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
        match = re.search(r'([0-9]{8,11}:[a-zA-Z0-9_-]{30,40})', content)
        if match:
            TOKEN = match.group(1)

def get_public_url():
    log_file = os.path.expanduser('~/cloudflared.log')
    if os.path.exists(log_file):
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            for line in reversed(lines):
                if 'trycloudflare.com' in line:
                    parts = line.split()
                    for p in parts:
                        if 'trycloudflare.com' in p and p.startswith('http'):
                            return p.strip()
    return "https://t.me/A18_SYSTEMS_bot"

def post_latest_track():
    if not TOKEN:
        print("❌ Не найден токен Telegram бота!")
        return

    tracks = sorted(glob.glob(os.path.join(PLAYLIST_DIR, "*.mp3")), key=os.path.getmtime, reverse=True)
    if not tracks:
        print("❌ Нет MP3 треков для публикации.")
        return

    track_path = tracks[0]
    track_name = os.path.basename(track_path).replace(".mp3", "").replace("_", " ")
    public_url = get_public_url()

    caption = (
        f"📻 <b>Радио-102 | Эфирный релиз</b>\n\n"
        f"🎵 <b>Трек:</b> <code>{track_name}</code>\n"
        f"⚡ <b>Стиль:</b> Степной этно-эмбиент / Нео-фолк (432Hz & DSP Synth)\n\n"
        f"Чистый сигнал без цифрового шума. Погружение в атмосферу простора и концентрации.\n\n"
        f"🌐 <a href='{public_url}'>Слушать прямой эфир на витрине</a>\n"
        f"🔑 <a href='https://t.me/A18_SYSTEMS_bot'>VIP-доступ в закрытый контур</a>\n\n"
        f"#AntiVavilon #Радио102 #Ethno #Ambient"
    )

    # Публикация в канал (или админу, если бот еще не админ в канале)
    target_chats = [VIP_CHANNEL_ID, ADMIN_ID]

    for target in target_chats:
        print(f"📡 Отправка трека в чат/канал {target}...")
        cmd = [
            "curl", "-s", "-X", "POST",
            f"https://api.telegram.org/bot{TOKEN}/sendAudio",
            "-F", f"chat_id={target}",
            "-F", f"audio=@{track_path}",
            "-F", f"caption={caption}",
            "-F", "parse_mode=HTML"
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print(f"📡 Ответ ({target}):", res.stdout[:150])

if __name__ == "__main__":
    post_latest_track()
