#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path

BASE = Path("/data/data/com.termux/files/home/AntiVavilon")
OUT_FILE = BASE / "data" / "crm" / "outreach_ready.jsonl"

def get_tg_credentials():
    token_file = BASE / "data" / "bot_token.txt"
    chat_file = BASE / "data" / "chat_id.txt"
    token = token_file.read_text(encoding="utf-8").strip() if token_file.exists() else ""
    chat_id = chat_file.read_text(encoding="utf-8").strip() if chat_file.exists() else "1853566764"
    return token, chat_id

def send_tg(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200
    except Exception as e:
        print(f"[!] Сбой отправки: {e}")
        return False

def stream_top_leads(target_count=5):
    if not OUT_FILE.exists():
        return []
    
    collected = []
    # Потоковое чтение по одной строке без загрузки файла целиком
    with open(OUT_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                lead = json.loads(line)
            except Exception:
                continue
            
            reg = lead.get("region", "")
            pitch = lead.get("pitch_text", "").lower()
            
            # Фильтр: только Костанай и Астана, исключаем вахты
            if reg in ["Костанай", "Астана"] and "камчатк" not in pitch:
                if lead.get("score", 0) >= 80:
                    collected.append(lead)
                    if len(collected) >= target_count:
                        break
    return collected

def main():
    token, chat_id = get_tg_credentials()
    if not token:
        print("[!] Токен не найден в data/bot_token.txt")
        return

    sample = stream_top_leads(target_count=5)
    if not sample:
        print("[!] Целевые лиды не найдены в файле.")
        return

    header_msg = (
        "🎯 <b>[Citadel A18] B2B OUTREACH — ПРЕДПРОСМОТР</b>\n"
        "Контрольная выборка топ-5 предложений (Костанай / Астана):"
    )
    send_tg(token, chat_id, header_msg)
    time.sleep(1)

    for i, lead in enumerate(sample, start=1):
        msg = (
            f"<b>#{i} | {lead['company']} ({lead['region']})</b>\n"
            f"⚡ Скор: <b>{lead.get('score', 80)}/100</b>\n"
            f"🔗 <a href='{lead['url']}'>Источник вакансии</a>\n\n"
            f"📝 <b>Текст оффера:</b>\n"
            f"<i>«{lead['pitch_text']}»</i>"
        )
        ok = send_tg(token, chat_id, msg)
        if ok:
            print(f"[✓] #{i} Доставлен: {lead['company']}")
        else:
            print(f"[!] #{i} Ошибка: {lead['company']}")
        time.sleep(1.2)

    print("\n[✓] Контрольный блок успешно передан в Telegram.")

if __name__ == "__main__":
    main()
