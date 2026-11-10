#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18-OmniPost Core
Суверенный автопостинг контура 'АнтиВавилон'.
Затраты на эксплуатацию: 0 KZT.
"""

import os
import sqlite3
import requests
import datetime

ENV_PATH = os.path.expanduser("~/AntiVavilon/.env")
DB_PATH = os.path.expanduser("~/AntiVavilon/omnipost.db")

def get_secret(key_name):
    val = os.getenv(key_name, "")
    if not val and os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith(f"{key_name}="):
                    val = line.strip().split("=", 1)[1].strip('"\'')
                    break
    return val

def publish_to_telegram_channel(text, channel_id=None):
    token = get_secret("TELEGRAM_BOT_TOKEN")
    if not channel_id:
        channel_id = get_secret("TELEGRAM_PUBLIC_CHANNEL") or "1853566764"
        
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": channel_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False
    }
    
    try:
        r = requests.post(url, json=payload, timeout=10)
        return r.status_code == 200, r.text
    except Exception as e:
        return False, str(e)

def process_queue():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, content, target_channels FROM publications WHERE status = 'pending' ORDER BY id ASC LIMIT 5")
    rows = cur.fetchall()
    
    for post_id, content, channels in rows:
        print(f"[*] Публикация ID {post_id} в каналы: {channels}...")
        success = False
        
        if "telegram" in channels:
            ok, res = publish_to_telegram_channel(content)
            if ok:
                success = True
            else:
                print(f"[!] Ошибка отправки TG: {res}")
                
        if success:
            now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("UPDATE publications SET status = 'published', published_at = ? WHERE id = ?", (now_str, post_id))
            conn.commit()
            print(f"[+] Пост ID {post_id} успешно опубликован без затрат.")
            
    conn.close()

if __name__ == "__main__":
    process_queue()
