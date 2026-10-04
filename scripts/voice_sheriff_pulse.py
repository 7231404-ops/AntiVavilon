#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import asyncio
import sqlite3
import subprocess
from pathlib import Path
import edge_tts
import requests

BASE_DIR = Path.home() / "AntiVavilon"
CONFIG_FILE = BASE_DIR / "tch20_v2" / "config" / "node.env"
DB_PATH = BASE_DIR / "tch20_v2" / "data" / "tch20_ledger.db"
OUTPUT_MP3 = BASE_DIR / "var" / "pulse_voice.mp3"
OUTPUT_OGG = BASE_DIR / "var" / "pulse_voice.ogg"

def get_env_credentials():
    token = None
    chat_id = None
    if CONFIG_FILE.exists():
        for line in CONFIG_FILE.read_text().splitlines():
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                token = line.split("=", 1)[1].strip("\"' ")
            elif line.startswith("SHERIFF_CHAT_ID="):
                chat_id = line.split("=", 1)[1].strip("\"' ")
    return token, chat_id

def collect_speech_text():
    treasury_kzt = 0.0
    paid_count = 0
    closing_acts = 0

    if DB_PATH.exists():
        try:
            conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=5)
            c = conn.cursor()
            c.execute("SELECT COALESCE(SUM(amount_kzt), 0), COUNT(*) FROM orders WHERE stage IN ('PAID', 'PROVENANCE_VERIFIED')")
            row = c.fetchone()
            if row:
                treasury_kzt, paid_count = row[0], row[1]
            c.execute("SELECT COUNT(*) FROM closing_acts")
            act_row = c.fetchone()
            if act_row:
                closing_acts = act_row[0]
            conn.close()
        except Exception:
            pass

    kzt_millions = int(treasury_kzt // 1_000_000)
    kzt_thousands = int((treasury_kzt % 1_000_000) // 1_000)

    sum_str = ""
    if kzt_millions > 0:
        sum_str += f"{kzt_millions} миллион "
    if kzt_thousands > 0:
        sum_str += f"{kzt_thousands} тысяч "
    sum_str += "тенге."

    text = (
        f"Докладываю статус узла Антивавилон. "
        f"В казне зафиксировано {sum_str} "
        f"Подтверждено ордеров: {paid_count}. "
        f"Закрывающих актов: {closing_acts}. "
        f"Службы узла активны. Регламент соблюдается."
    )
    return text

async def synthesize(text, mp3_path):
    communicate = edge_tts.Communicate(text, voice="ru-RU-DmitryNeural")
    await communicate.save(str(mp3_path))

def convert_to_opus(mp3_path, ogg_path):
    subprocess.run([
        "ffmpeg", "-y", "-i", str(mp3_path),
        "-c:a", "libopus", "-b:a", "32k",
        str(ogg_path)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def send_voice_telegram(token, chat_id, ogg_path):
    url = f"https://api.telegram.org/bot{token}/sendVoice"
    with open(ogg_path, "rb") as audio:
        files = {"voice": audio}
        data = {"chat_id": chat_id, "caption": "🎙 Голосовой рапорт Шерифу"}
        resp = requests.post(url, data=data, files=files, timeout=15)
        if resp.status_code != 200:
            print(f"[!] Ошибка отправки: {resp.status_code} {resp.text}", file=sys.stderr)
            sys.exit(1)

def main():
    token, chat_id = get_env_credentials()
    if not token or not chat_id:
        print("[!] Не задан токен или chat_id в node.env", file=sys.stderr)
        sys.exit(1)

    speech_text = collect_speech_text()
    asyncio.run(synthesize(speech_text, OUTPUT_MP3))
    convert_to_opus(OUTPUT_MP3, OUTPUT_OGG)
    send_voice_telegram(token, chat_id, OUTPUT_OGG)
    print("[+] Голосовой рапорт успешно отправлен в Telegram.")

if __name__ == "__main__":
    main()
