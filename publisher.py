import os
import glob
import requests

BOT_TOKEN = ''
# Укажи ваш ID канала/чата (например, '-100XXXXXXXXXX' или свой Telegram user_id)
CHANNEL_ID = '1853566764'

BASE_DIR = os.path.expanduser('~/AntiVavilon')
SHORTS_DIR = os.path.join(BASE_DIR, 'media/video/ready_shorts')
SENT_LOG = os.path.join(BASE_DIR, 'sent_shorts.txt')

def get_latest_short():
    files = sorted(glob.glob(os.path.join(SHORTS_DIR, '*.mp4')), key=os.path.getmtime, reverse=True)
    if not files:
        return None
    
    sent = []
    if os.path.exists(SENT_LOG):
        with open(SENT_LOG, 'r', encoding='utf-8') as f:
            sent = [line.strip() for line in f.readlines()]
            
    for video in files:
        if video not in sent:
            return video
    return None

def publish():
    if CHANNEL_ID == '0':
        print("[!] PUBLISHER: Укажите реальный CHANNEL_ID в publisher.py для выгрузки в Telegram.")
        return

    video = get_latest_short()
    if not video:
        print("[📢 PUBLISHER] Нет новых невыгруженных Shorts.")
        return

    print(f"[📢 PUBLISHER] Выгрузка ролика: {os.path.basename(video)}...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
    
    try:
        with open(video, 'rb') as v_file:
            payload = {'chat_id': CHANNEL_ID, 'caption': '🎬 Новый эксклюзивный Shorts от AntiVavilon FM! #Костанай #AI #Radio'}
            files = {'video': v_file}
            res = requests.post(url, data=payload, files=files, timeout=60)
            
        if res.status_code == 200:
            print("[✓ PUBLISHER] Успешно опубликовано!")
            with open(SENT_LOG, 'a', encoding='utf-8') as f:
                f.write(f"{video}\n")
        else:
            print(f"[!] Ошибка отправки Telegram API: {res.text}")
    except Exception as e:
        print(f"[!] Исключение при выгрузке: {e}")

if __name__ == '__main__':
    publish()
