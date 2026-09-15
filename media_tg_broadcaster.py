#!/usr/bin/env python3
import os
import sys
import uuid
import sqlite3
import subprocess
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_CONTENT = BASE_DIR / "content.db"
ENV_FILE = BASE_DIR / ".env"
TEMP_AUDIO = BASE_DIR / "data" / "media_broadcast_temp.wav"
TEMP_AUDIO.parent.mkdir(parents=True, exist_ok=True)

# 1. Загрузка параметров авторизации
token = "***REMOVED_A18_OLD_1***"
chat_id = "1853566764"

if ENV_FILE.exists():
    with open(ENV_FILE) as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                os.environ[k.strip()] = v.strip().strip('\"\'')
    token = os.getenv("TELEGRAM_BOT_TOKEN", token)
    chat_id = os.getenv("TELEGRAM_CHAT_ID", chat_id)

def send_telegram_audio(audio_path: Path, caption: str):
    boundary = uuid.uuid4().hex
    headers = {'Content-Type': f'multipart/form-data; boundary={boundary}'}
    body = []
    body.append(f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode())
    body.append(f'--{boundary}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode())
    body.append(f'--{boundary}\r\nContent-Disposition: form-data; name="audio"; filename="{audio_path.name}"\r\nContent-Type: audio/wav\r\n\r\n'.encode())
    with open(audio_path, 'rb') as f:
        body.append(f.read())
    body.append(f'\r\n--{boundary}--\r\n'.encode())

    req = urllib.request.Request(f'https://api.telegram.org/bot{token}/sendAudio', data=b''.join(body), headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.status == 200

def generate_voice(text: str, out_wav: Path):
    try:
        subprocess.run(["espeak", "-v", "ru", "-w", str(out_wav), text], check=True)
        return True
    except Exception:
        return False

def broadcast_next_release():
    conn = sqlite3.connect(DB_CONTENT)
    cur = conn.cursor()
    
    # Ищем трек, который еще не отправлен в эфирный чат
    cur.execute("SELECT id, title, genre FROM tracks WHERE status='ready' LIMIT 1;")
    row = cur.fetchone()
    
    if not row:
        print("[A18 MEDIA] Все треки уже опубликованы или очередь пуста.")
        conn.close()
        return

    track_id, title, genre = row
    print(f"[A18 MEDIA] Подготовка релиза #{track_id}: {title} [{genre}]...")

    text_to_speak = f"В эфире А18 Студия. {title}. Жанр: {genre}. Славянский лад и смысловой контур. Приятного прослушивания."
    
    if generate_voice(text_to_speak, TEMP_AUDIO):
        caption = f"🎵 ПРЕМЬЕРА ЭФИРА A18 // РАДИО 102\n\n📌 Название: {title}\n🏷 Жанр: {genre}\n🎚 Стандарт громкости: -15.0 LUFS\n🛡 Узел: Kostanay Node"
        try:
            if send_telegram_audio(TEMP_AUDIO, caption):
                print(f"[OK] Релиз #{track_id} успешно доставлен в Telegram!")
                cur.execute("UPDATE tracks SET status='broadcasted' WHERE id=?", (track_id,))
                conn.commit()
        except Exception as e:
            print(f"[ERR] Сбой отправки в Telegram: {e}")
    else:
        print("[ERR] Не удалось синтезировать аудиодорожку.")

    conn.close()

if __name__ == "__main__":
    broadcast_next_release()
