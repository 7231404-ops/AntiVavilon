import sys
import os
import requests

BOT_TOKEN = ''
CHANNEL_ID = '@your_channel_name'  # Замени на username канала или ID чата

def send_now_playing(track_name):
    if CHANNEL_ID == '@your_channel_name':
        return
        
    clean_title = os.path.basename(track_name).replace('.mp3', '').replace('_', ' ')
    text = f"🎶 **В ЭФИРЕ РАДИО 102:**\n└ <i>{clean_title}</i>\n\n🎙 Присылайте свои треки и голосовые в бота!"
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHANNEL_ID, "text": text, "parse_mode": "HTML"}
    try:
        requests.post(url, data=data, timeout=3)
    except Exception:
        pass

if __name__ == '__main__':
    if len(sys.argv) > 1:
        send_now_playing(sys.argv[1])
