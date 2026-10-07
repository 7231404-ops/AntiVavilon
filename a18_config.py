#!/usr/bin/env python3
import os

ENV_FILE = os.path.expanduser("~/AntiVavilon/.control_channel.env")
ALERT_SCRIPT = os.path.expanduser("~/AntiVavilon/send_tg_alert.sh")

BOT_TOKEN = None
ALLOWED_CHAT_ID = None

def parse_val(line):
    parts = line.split("=", 1)
    if len(parts) < 2:
        return None
    val = parts[1].strip()
    for q in ('"', "'"):
        if val.startswith(q) and val.endswith(q):
            val = val[1:-1]
    return val.strip()

if os.path.exists(ENV_FILE):
    with open(ENV_FILE, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                BOT_TOKEN = parse_val(line)
            elif line.startswith("TELEGRAM_CHAT_ID="):
                v = parse_val(line)
                if v and v.isdigit():
                    ALLOWED_CHAT_ID = int(v)

if not BOT_TOKEN and os.path.exists(ALERT_SCRIPT):
    with open(ALERT_SCRIPT, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if line.startswith("BOT_TOKEN="):
                BOT_TOKEN = parse_val(line)
            elif line.startswith("CHAT_ID="):
                v = parse_val(line)
                if v and v.isdigit():
                    ALLOWED_CHAT_ID = int(v)
