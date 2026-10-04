#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import asyncio
import subprocess
import sys
import re
from pathlib import Path
import edge_tts
import requests

BASE_DIR = Path.home() / "AntiVavilon"
CONFIG = BASE_DIR / "tch20_v2" / "config" / "node.env"
PULSE_SCRIPT = BASE_DIR / "scripts" / "sheriff_pulse.py"
TMP_DIR = BASE_DIR / "var" / "tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "ru-RU-DmitryNeural"
RATE = "+5%"

def load_config(path: Path) -> dict:
    cfg = {}
    if not path.exists():
        sys.exit(f"[CRITICAL] Config file not found: {path}")
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg

def build_speech_text(raw: str) -> str:
    def grab(pattern, default="не определено"):
        m = re.search(pattern, raw)
        return m.group(1).strip() if m else default

    kazna_raw = grab(r"Kazna \(Settled\):\s*([\d\s,\.]+)\s*KZT", "ноль")
    # Преобразуем число для ровного чтения синтезатором
    kazna_clean = kazna_raw.split(".")[0].replace(",", " ").strip()

    paid = grab(r"Paid Orders:\s*(\d+)", "0")
    acts = grab(r"Closing Acts:\s*(\d+)", "0")
    bat = grab(r"Power/Battery:\s*(\d+)%", "неизвестно")

    gw = "работает" if "Ingress L1:      UP" in raw else "отключен"
    bot = "работает" if "Telegram Bot:    UP" in raw else "отключен"
    cron = "активен" if "CROND Daemon:    ACTIVE" in raw else "остановлен"
    snap = "проверен и стабилен" if "Snapshot Check:  OK" in raw else "требует внимания"

    return (
        f"Докладываю статус узла. "
        f"Казна составляет {kazna_clean} тенге. "
        f"Оплаченных ордеров: {paid}. "
        f"Закрывающих актов: {acts}. "
        f"Резервный слепок {snap}. "
        f"Шлюз {gw}, бот {bot}, планировщик {cron}. "
        f"Уровень батареи: {bat} процентов."
    )

async def tts(text: str, mp3_path: Path) -> None:
    comm = edge_tts.Communicate(text, voice=VOICE, rate=RATE)
    await comm.save(str(mp3_path))

def to_ogg(mp3: Path) -> Path:
    ogg = mp3.with_suffix(".ogg")
    subprocess.run([
        "ffmpeg", "-y", "-i", str(mp3),
        "-c:a", "libopus", "-b:a", "32k", "-ar", "48000",
        str(ogg)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return ogg

def send_voice(token: str, chat_id: str, ogg: Path) -> None:
    url = f"https://api.telegram.org/bot{token}/sendVoice"
    with ogg.open("rb") as f:
        r = requests.post(
            url,
            data={"chat_id": chat_id, "caption": "🎙 Голосовой рапорт Шерифу"},
            files={"voice": f},
            timeout=25,
        )
    if r.status_code != 200:
        sys.exit(f"[ERROR] sendVoice failed with HTTP {r.status_code}: {r.text}")
    print("[+] Голосовой рапорт успешно доставлен Шерифу.")

def main():
    cfg = load_config(CONFIG)
    token = cfg.get("TELEGRAM_BOT_TOKEN")
    chat_id = cfg.get("SHERIFF_CHAT_ID")
    if not token or not chat_id:
        sys.exit("[CRITICAL] TELEGRAM_BOT_TOKEN or SHERIFF_CHAT_ID missing in config!")

    raw = subprocess.check_output(["python3", str(PULSE_SCRIPT)]).decode("utf-8")
    text = build_speech_text(raw)

    mp3 = TMP_DIR / "pulse.mp3"
    ogg = TMP_DIR / "pulse.ogg"

    asyncio.run(tts(text, mp3))
    to_ogg(mp3)
    send_voice(token, chat_id, ogg)

if __name__ == "__main__":
    main()
