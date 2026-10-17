#!/usr/bin/env python3
import time
import json
import urllib.request
import urllib.parse
import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN = "${TELEGRAM_BOT_TOKEN}"
ALLOWED_CHAT_ID = "1853566764"
API_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}"
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")

# Импорт ядра летописи
sys.path.append(os.path.join(BASE_DIR, "scripts"))
try:
    import kst_memory_core
except ImportError:
    kst_memory_core = None

user_state = {}

def send_message(chat_id, text):
    try:
        url = f"{API_URL}/sendMessage"
        data = urllib.parse.urlencode({
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }).encode("utf-8")
        req = urllib.request.Request(url, data=data)
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print(f"Ошибка отправки: {e}")

def download_telegram_file(file_id, dest_path):
    get_file_url = f"{API_URL}/getFile?file_id={file_id}"
    req = urllib.request.Request(get_file_url)
    with urllib.request.urlopen(req, timeout=15) as resp:
        file_info = json.loads(resp.read().decode("utf-8"))
        file_path = file_info["result"]["file_path"]

    download_url = f"{FILE_URL}/{file_path}"
    req_file = urllib.request.Request(download_url)
    with urllib.request.urlopen(req_file, timeout=60) as resp, open(dest_path, "wb") as f:
        f.write(resp.read())
    return True

def get_treasury_summary():
    try:
        if os.path.exists(REPORT_FILE):
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            losses = d.get("loss_zones", [])
            total = sum(float(l.get("financial_damage_kzt", 0)) for l in losses)
            fee = total * 0.15
            root_hash = d.get("facts", [{}])[-1].get("hash", "Н/Д")[:16]
            return (
                f"💰 *КАЗНА УЗЛА A18.SYSTEMS*\n"
                f"• Доказанный ущерб: `{total:,.2f} KZT`\n"
                f"• Доля A18 (15% Success Fee): `{fee:,.2f} KZT`\n"
                f"• Корень SHA-256: `{root_hash}...`"
            )
    except Exception as e:
        return f"Ошибка расчета Казны: {e}"
    return "Данные отсутствуют"

def generate_evidence_summary():
    try:
        if os.path.exists(REPORT_FILE):
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            facts = d.get("facts", [])
            return f"📊 *РЕЕСТР ДОКАЗАТЕЛЬСТВ*: зафиксировано {len(facts)} инцидентов."
    except Exception:
        pass
    return "Реестр пуст."

def get_stories_summary():
    index_path = os.path.join(BASE_DIR, "memory_of_kostanay", "db", "index.json")
    if not os.path.exists(index_path):
        return "📜 Летопись памяти пуста. Используйте /memory для первой записи."
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            stories = json.load(f)
        if not stories:
            return "📜 Летопись памяти пуста."
        res = [f"📜 *ЛЕТОПИСЬ ПАМЯТИ КОСТАНАЯ* (Всего: {len(stories)})\n"]
        for s in stories[-5:]:
            tags_str = ", ".join(f"#{t}" for t in s.get("tags", []))
            res.append(f"• *{s['id']}*: {s['title']} ({s.get('year', 'Н/Д')})\n  Район: `{s.get('district', 'Город')}` | {tags_str}")
        return "\n".join(res)
    except Exception as e:
        return f"Ошибка чтения летописи: {e}"

def poll():
    offset = 0
    print("[+] Пульт управления Telegram запущен и ожидает команды...")

    while True:
        try:
            url = f"{API_URL}/getUpdates?offset={offset}&timeout=20"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for item in data.get("result", []):
                    offset = item["update_id"] + 1
                    msg = item.get("message", {})
                    chat_id = str(msg.get("chat", {}).get("id", ""))
                    text = msg.get("text", "").strip()
                    voice = msg.get("voice") or msg.get("audio")

                    if chat_id != ALLOWED_CHAT_ID:
                        continue

                    # Обработка входящего голосового сообщения
                    if voice:
                        send_message(chat_id, "⏳ Получено голосовое сообщение. Загрузка в буфер архива...")
                        file_id = voice["file_id"]
                        intake_dir = os.path.join(BASE_DIR, "memory_of_kostanay", "intake")
                        os.makedirs(intake_dir, exist_ok=True)
                        raw_file = os.path.join(intake_dir, f"voice_{int(time.time())}.ogg")

                        if download_telegram_file(file_id, raw_file):
                            state = user_state.get(chat_id, {})
                            title = state.get("title", f"Голос Костаная #{int(time.time()) % 1000}")
                            district = state.get("district", "Центр")
                            year = state.get("year", 2026)
                            author = msg.get("from", {}).get("first_name", "Житель города")

                            if kst_memory_core:
                                try:
                                    story_id = kst_memory_core.register_story(
                                        raw_audio_path=raw_file,
                                        title=title,
                                        author=author,
                                        district=district,
                                        year=year,
                                        tags=["голос", district],
                                        transcript="[Запись из Telegram-шлюза]",
                                        language="ru"
                                    )
                                    send_message(
                                        chat_id,
                                        f"✅ *История зафиксирована в Летописи!*\n"
                                        f"• ID: `{story_id}`\n"
                                        f"• Название: {title}\n"
                                        f"• Автор: {author}\n"
                                        f"• Район: {district} ({year})\n"
                                        f"Аудио мастер сохранено и готово к ротации."
                                    )
                                    user_state[chat_id] = {}
                                except Exception as err:
                                    send_message(chat_id, f"❌ Ошибка регистрации: {err}")
                            else:
                                send_message(chat_id, "⚠️ Модуль kst_memory_core не загружен.")
                        continue

                    # Обработка текстовых команд
                    if text in ["/status", "/ping"]:
                        send_message(chat_id, "⚡ *СТАТУС*: Все системы узла A18 работают в штатном режиме.")
                    elif text == "/treasury":
                        send_message(chat_id, get_treasury_summary())
                    elif text == "/report":
                        send_message(chat_id, generate_evidence_summary() + "\n\n" + get_treasury_summary())
                    elif text == "/audit":
                        subprocess.run(["python3", os.path.join(BASE_DIR, "a18_system_audit.py")])
                        send_message(chat_id, "📝 Системный аудит выполнен. Лог обновлен.")
                    elif text == "/stories":
                        send_message(chat_id, get_stories_summary())
                    elif text == "/memory":
                        user_state[chat_id] = {"district": "Костанай", "year": 2026}
                        send_message(
                            chat_id,
                            "🎙 *ЗАПИСЬ В ЛЕТОПИСЬ КОСТАНАЯ*\n"
                            "Отправьте голосовое сообщение с воспоминанием или историей о городе.\n\n"
                            "Запись будет нормализована, проиндексирована и сохранена в суверенный архив."
                        )
        except Exception:
            time.sleep(3)

if __name__ == "__main__":
    poll()
