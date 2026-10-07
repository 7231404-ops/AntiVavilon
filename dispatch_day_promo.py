import os
import json
import re
import requests

def get_tg_creds():
    token, chat_id = None, None
    for cfg in ["a18_config.json", "config.json", ".env"]:
        if os.path.exists(cfg):
            try:
                with open(cfg, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    token = d.get("telegram_token") or d.get("BOT_TOKEN") or d.get("tg_token")
                    chat_id = d.get("chat_id") or d.get("CHAT_ID") or d.get("channel_id")
                    if token and chat_id:
                        return str(token), str(chat_id)
            except Exception:
                pass

    for bot_script in ["a18_control_center.py", "a18_tg_reporter.py", "a18_telegram_bot.py"]:
        if os.path.exists(bot_script):
            with open(bot_script, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                t_match = re.search(r'''(?:BOT_TOKEN|TOKEN|token)\s*=\s*["']([0-9]{8,11}:[a-zA-Z0-9_-]{35})["']''', content)
                c_match = re.search(r'''(?:CHAT_ID|chat_id)\s*=\s*["']?(-?[0-9]{6,15})["']?''', content)
                if t_match:
                    token = t_match.group(1)
                if c_match:
                    chat_id = c_match.group(1)
                if token and chat_id:
                    return str(token), str(chat_id)
    return token, chat_id

token, chat_id = get_tg_creds()
print(f"[*] Токен Telegram: {'НАЙДЕН' if token else 'НЕ НАЙДЕН'}")
print(f"[*] ID получателя: {chat_id if chat_id else 'НЕ НАЙДЕН'}")

with open("evidence_report.json", "r", encoding="utf-8") as f:
    rep = json.load(f)

facts_count = len(rep.get("facts", []))
latest_hash = rep.get("integrity", {}).get("latest_hash", "0"*64)[:16]

caption = (
    "📊 *ДНЕВНОЙ РАПОРТ УЗЛА А18.SYSTEMS*\n"
    "📍 *Локация:* ст. Костанай (ТЧ-20)\n"
    "⏰ *Время:* 06.10.2026 17:05 ALMT\n"
    "---------------------------------------\n"
    f"• *Подтвержденных инцидентов:* `{facts_count}` (Крайний: EV-010)\n"
    "• *Предотвращенный ущерб:* `133,676.80 KZT`\n"
    "• *Фонд Казны A18 (15%):* `20,051.52 KZT`\n"
    f"• *Корень цепи SHA-256:* `{latest_hash}...`\n"
    "• *Юридических актов:* `8` (вкл. ACT-EV-010)\n"
    "---------------------------------------\n"
    "📻 *РАДИО-102 (432 Гц) & ТЧ-20 ПРОМО*\n"
    "Контур автономен. Стабилизация накопителя: 21 ГБ (91%)."
)

# Синхронизация видео в media/
video_src = "/storage/emulated/0/Download/Shorts_TCH20_432Hz.mp4"
target_video = os.path.expanduser("~/AntiVavilon/media/Shorts_TCH20_432Hz.mp4")
os.makedirs(os.path.dirname(target_video), exist_ok=True)

if os.path.exists(video_src) and not os.path.exists(target_video):
    os.system(f"cp '{video_src}' '{target_video}'")

active_video = target_video if os.path.exists(target_video) else (video_src if os.path.exists(video_src) else None)

if token and chat_id:
    if active_video:
        print(f"[*] Передача видео-рапорта ({active_video})...")
        url = f"https://api.telegram.org/bot{token}/sendVideo"
        with open(active_video, "rb") as vf:
            r = requests.post(url, data={"chat_id": chat_id, "caption": caption, "parse_mode": "Markdown"}, files={"video": vf}, timeout=120)
        print("[+] Статус отправки видео:", r.json().get("ok"))
    else:
        print("[*] Видео не найдено, передача текста...")
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        r = requests.post(url, json={"chat_id": chat_id, "text": caption, "parse_mode": "Markdown"}, timeout=30)
        print("[+] Статус отправки текста:", r.json().get("ok"))
else:
    print("[-] Не удалось получить учетные данные Telegram. Проверьте токены.")
