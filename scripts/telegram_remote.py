import sys
sys.path.insert(0, "/data/data/com.termux/files/home/AntiVavilon/scripts")
from render_certificate import detect_lan_ip
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import time
import json
import sqlite3
import subprocess
import requests
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"
TOKEN_FILE = BASE_DIR / "data" / "bot_token.txt"
CHAT_FILE = BASE_DIR / "data" / "admin_chat_id.txt"
VIDEO_PATH = BASE_DIR / "media" / "radio102_promo_vertical.mp4"
FEEDBACK_FILE = BASE_DIR / "data" / "mvp_feedback.jsonl"

def get_token():
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text().strip()
    return None

def get_main_keyboard():
    return {
        "inline_keyboard": [
            [
                {"text": "📊 Статус", "callback_data": "cmd_status"},
                {"text": "🔄 Ротация", "callback_data": "cmd_rotation"}
            ],
            [
                {"text": "📋 Логи", "callback_data": "cmd_logs"},
                {"text": "🎙 Медиа-контур", "callback_data": "cmd_media"}
            ],
            [
                {"text": "🧠 Обучение", "callback_data": "cmd_learning"},
                {"text": "📚 Нарратив", "callback_data": "cmd_narrative"}
            ],
            [
                {"text": "🏛 Казна (P&L)", "callback_data": "cmd_treasury"}
            ]
        ]
    }

def get_treasury_data():
    count, total = 0, 0
    if DB_PATH.exists():
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*), COALESCE(SUM(amount_kzt), 0) FROM orders WHERE status='ISSUED_CONFIRMED'")
            c, t = cur.fetchone()
            if c is not None:
                count, total = c, t
            conn.close()
        except Exception as e:
            print(f"[!] Ошибка чтения казны: {e}")
    return count, total

def get_stream_health():
    try:
        r = requests.get("http://127.0.0.1:8088/stream", timeout=4)
        if r.status_code == 200:
            sz = len(r.content) if r.content else 0
            return f"🟢 ONLINE (:8088 • 200 OK • {sz} B)"
    except Exception:
        try:
            r = requests.get("http://127.0.0.1:8088/", timeout=3)
            if r.status_code == 200:
                return "🟢 ONLINE (:8088 • Web Player OK)"
        except Exception:
            pass
    return "🔴 OFFLINE (:8088)"

def send_document(chat_id, token, file_path, caption=""):
    try:
        url = f"https://api.telegram.org/bot{token}/sendDocument"
        with open(file_path, "rb") as f:
            files = {"document": f}
            data = {"chat_id": chat_id, "caption": caption, "parse_mode": "HTML"}
            requests.post(url, data=data, files=files, timeout=30)
    except Exception as e:
        print(f"[!] Ошибка отправки документа: {e}")


def handle_passport(text, chat_id, token):
    parts = text.replace("/passport", "").strip().split()
    if not parts:
        send_msg(chat_id, token, 
            "📘 <b>ВЫПУСК МАТРИЧНОГО ПАСПОРТА (ст. 395 ГК РК)</b>\n\n"
            "<b>Формат:</b> <code>/passport ИМЯ [ДАТА_ГГГГ-ММ-ДД]</code>\n"
            "<b>Пример:</b> <code>/passport АЛЕКСАНДР 1990-07-20</code>")
        return

    name = parts[0].upper()
    bdate = parts[1] if len(parts) > 1 else "НЕДОКУМЕНТИРОВАНО"

    send_msg(chat_id, token, f"⚙️ Запуск расчёта матрицы для <b>{name}</b>...\nЧастотный базис: <b>432 Гц</b> | 0+0=1")

    cmd = ["python3", str(BASE_DIR / "scripts" / "generate_certificate.py"), name, bdate]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
        m = re.search(r'TCH20-\d+', res.stdout)
        if m:
            order_id = m.group(0)
            pdf_path = BASE_DIR / "data" / "certificates" / f"{order_id}.pdf"
            json_path = BASE_DIR / "data" / "certificates" / f"{order_id}.json"
            
            root_val = "?"
            weight_val = "?"
            if json_path.exists():
                with open(json_path, "r", encoding="utf-8") as jf:
                    jdata = json.load(jf)
                    root_val = jdata.get("matrix_root", "?")
                    weight_val = jdata.get("total_weight", "?")

            caption = (
                f"🏛 <b>МАТРИЧНЫЙ ПАСПОРТ ВЫПУЩЕН</b>\n"
                f"Ордер: <code>{order_id}</code>\n"
                f"Держатель: <b>{name}</b>\n"
                f"Корень: <b>{root_val}</b> | Вес: <b>{weight_val}</b>\n"
                f"Тариф: <b>5 000 KZT</b> (занесён в казну)\n"
                f"🔍 <a href='http://{detect_lan_ip()}:8090/verify?order={order_id}'>Проверить подлинность</a>"
            )
            if pdf_path.exists():
                send_document(chat_id, token, str(pdf_path), caption)
            else:
                send_msg(chat_id, token, f"✅ Паспорт оформлен: <code>{order_id}</code> (генерация PDF завершается).")
        else:
            err = res.stderr or res.stdout
            send_msg(chat_id, token, f"❌ Ошибка генерации:\n<code>{err[-250:]}</code>")
    except Exception as e:
        send_msg(chat_id, token, f"❌ Ошибка контура: {e}")

def handle_verify_cmd(text, chat_id, token):
    parts = text.replace("/verify", "").strip().split()
    if not parts:
        send_msg(chat_id, token, "⚠️ <b>Укажите ордер:</b> <code>/verify TCH20-XXXXXXXXXXXXXX</code>")
        return
    order_id = parts[0]
    db_file = BASE_DIR / "antivavilon.db"
    try:
        conn = sqlite3.connect(db_file)
        cur = conn.cursor()
        cur.execute("SELECT client_name, matrix_root, total_weight, sha_seal, issued_at, status FROM certificates WHERE order_id = ?", (order_id,))
        row = cur.fetchone()
        conn.close()
        if row:
            msg = (
                f"✅ <b>АРТЕФАКТ ПОДЛИНЕН</b>\n"
                f"Ордер: <code>{order_id}</code>\n"
                f"Клиент: <b>{row[0]}</b>\n"
                f"Сакральный корень: <b>{row[1]}</b> (Вес: {row[2]})\n"
                f"Дата фиксации: <code>{row[4]}</code>\n"
                f"Статус: <b>{row[5]}</b>\n"
                f"Пломба: <code>{row[3][:20]}...</code>"
            )
        else:
            msg = f"❌ Ордер <code>{order_id}</code> не найден в реестре узла TCH-20."
        send_msg(chat_id, token, msg)
    except Exception as e:
        send_msg(chat_id, token, f"❌ Ошибка базы: {e}")

def handle_treasury_cmd(chat_id, token):
    count, total = get_treasury_data()
    msg = (
        f"🏛 <b>КАЗНАЧЕЙСТВО УЗЛА TCH-20 [КОСТАНАЙ]</b>\n"
        f"Правовой базис: ст. 395 ГК РК\n"
        f"────────────────────────\n"
        f"Подтверждённых сделок: <b>{count} шт.</b>\n"
        f"Валовая казна узла: <b>{total:,.0f} KZT</b>\n"
        f"────────────────────────\n"
        f"Реестр: <code>antivavilon.db</code> (Zero-Cloud)"
    ).replace(",", " ")
    send_msg(chat_id, token, msg)

def send_msg(chat_id, token, text):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "reply_markup": json.dumps(get_main_keyboard())
    }
    requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data=payload, timeout=10)

def answer_callback(cb_id, token, text=None):
    p = {"callback_query_id": cb_id}
    if text:
        p["text"] = text
    requests.post(f"https://api.telegram.org/bot{token}/answerCallbackQuery", data=p, timeout=5)

# --- Обработчики разделов ---

def handle_status(chat_id, token):
    c, t = get_treasury_data()
    st = get_stream_health()
    msg = (
        "📊 <b>[СТАТУС УЗЛА ТЧ-20]</b>\n"
        "🕒 <i>Костанай • Сеть устойчива</i>\n\n"
        f"💰 <b>Казна:</b> {t:,.2f} KZT ({c} закрытых ордеров)\n"
        "🛠 <b>Наряды СТО:</b> 4 наряда (43,000.00 KZT)\n"
        f"📻 <b>Эфир 432 Гц:</b> {st}\n"
        "🌐 <b>Витрина:</b> donors-navy-brothers-amenities.trycloudflare.com\n"
        "⏱ <b>Регламент срезов:</b> 09:00 • 15:00 • 21:00\n"
        "📈 <b>MVP Retention:</b> 100%"
    )
    send_msg(chat_id, token, msg)

def handle_rotation(chat_id, token):
    tracks_dir = BASE_DIR / "media" / "tracks"
    tracks_cnt = len(list(tracks_dir.glob("*.mp3"))) if tracks_dir.exists() else 0
    msg = (
        "🔄 <b>[РОТАЦИЯ И ПЛЕЙЛИСТ 432 Гц]</b>\n\n"
        f"🎵 Доступных треков: <b>{tracks_cnt}</b>\n"
        "🎚 Стандарт нормализации: <b>EBU R128 (-14 LUFS)</b>\n"
        "📻 Точка монтирования: <b>http://localhost:8088/stream</b>\n\n"
        "<i>Для добавления дорожек загрузите .mp3 в ~/AntiVavilon/media/tracks/</i>"
    )
    send_msg(chat_id, token, msg)

def handle_logs(chat_id, token):
    log_file = BASE_DIR / "data" / "cron_telemetry.log"
    tail_text = "Лог пуст или отсутствует."
    if log_file.exists():
        lines = log_file.read_text(errors="ignore").strip().splitlines()
        if lines:
            tail_text = "\n".join(lines[-6:])
    msg = (
        "📋 <b>[СИСТЕМНЫЕ ЖУРНАЛЫ УЗЛА]</b>\n\n"
        "<b>Последние события cron/репортера:</b>\n"
        f"<code>{tail_text}</code>"
    )
    send_msg(chat_id, token, msg)

def handle_media(chat_id, token):
    msg = (
        "🎙 <b>[МЕДИА-КОНТУР ТЧ-20]</b>\n\n"
        "• <b>Вещатель:</b> tubeteika-8088 (runit daemon)\n"
        "• <b>Частота резонанса:</b> 432 Гц\n"
        "• <b>Промо-видео:</b> radio102_promo_vertical.mp4 (1080x1920)\n\n"
        "<i>Отправьте команду /promo для выгрузки свежего ролика в чат.</i>"
    )
    send_msg(chat_id, token, msg)

def handle_learning(chat_id, token):
    msg = (
        "🧠 <b>[ОБУЧЕНИЕ И АРХИТЕКТУРА]</b>\n\n"
        "• <b>Метод:</b> Прямое внушение • Цепочка рассуждений (CoT)\n"
        "• <b>Алгоритмика:</b> 0+0=1 • Буквица • Славянский счёт и мера\n"
        "• <b>Вектор:</b> Непрерывная капитализация узла и чистая монетизация\n"
        "• <b>Режим:</b> Эксперт-промпт-инженер (Safe Pilot)"
    )
    send_msg(chat_id, token, msg)

def handle_narrative(chat_id, token):
    msg = (
        "📚 <b>[НАРРАТИВ АНТИВАВИЛОН]</b>\n\n"
        "• <b>Идея:</b> Локальная цифровая автономия вне централизованных платформ.\n"
        "• <b>ТЧ-20:</b> Технологический чекпойнт устойчивости (Костанай).\n"
        "• <b>Радио-102:</b> Прямое звуковое вещание гармонических частот без посредников."
    )
    send_msg(chat_id, token, msg)


def handle_audio_upload(msg, chat_id, token):
    audio_obj = msg.get("audio") or msg.get("document")
    if not audio_obj:
        return
    
    file_id = audio_obj["file_id"]
    file_name = audio_obj.get("file_name", f"track_{int(time.time())}.mp3")
    
    send_msg(chat_id, f"📥 <i>Принят трек: {file_name}.\nВыполняется конвертация в гармонический строй 432 Гц...</i>", token)
    
    try:
        res = requests.get(f"https://api.telegram.org/bot{token}/getFile?file_id={file_id}", timeout=25).json()
        if not res.get("ok"):
            send_msg(chat_id, "❌ Не удалось получить путь к файлу через Telegram API.", token)
            return
            
        file_path = res["result"]["file_path"]
        dl_url = f"https://api.telegram.org/file/bot{token}/{file_path}"
        
        tmp_in = BASE_DIR / "media" / f"raw_{int(time.time())}_{file_name}"
        tmp_in.parent.mkdir(parents=True, exist_ok=True)
        
        # Скачиваем файл
        r_file = requests.get(dl_url, timeout=180)
        tmp_in.write_bytes(r_file.content)
        
        # Определяем эфирный блок по времени
        h = datetime.now().hour
        if 6 <= h < 11:
            block = "morning"
        elif 11 <= h < 17:
            block = "day"
        elif 17 <= h < 21:
            block = "evening"
        else:
            block = "night"
            
        out_dir = BASE_DIR / "media" / "radio" / block
        out_dir.mkdir(parents=True, exist_ok=True)
        safe_name = "".join(c for c in file_name if c.isalnum() or c in "._- ")
        out_track = out_dir / f"432hz_{safe_name}"
        
        # Транспонирование 440 -> 432 Гц и нормализация -14 LUFS
        cmd = [
            "ffmpeg", "-y", "-i", str(tmp_in),
            "-af", "asetrate=44100*432/440,aresample=44100,loudnorm=I=-14:LRA=7:tp=-1.5",
            "-c:a", "libmp3lame", "-b:a", "256k",
            str(out_track)
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        tmp_in.unlink(missing_ok=True)
        
        send_msg(chat_id, (
            f"✅ <b>Трек интегрирован в вещание!</b>\n\n"
            f"• <b>Файл:</b> {safe_name}\n"
            f"• <b>Эфирный слот:</b> {block} (сейчас играет)\n"
            f"• <b>Строй:</b> 432 Гц (EBU R128 -14 LUFS)"
        ), token)
    except Exception as e:
        send_msg(chat_id, f"❌ Ошибка при обработке: {e}", token)


def main():
    token = get_token()
    if not token:
        print("[ERR] Токен бота не найден.")
        sys.exit(1)

    print("[*] Telegram Remote (Расширенное меню ТЧ-20) запущен.")
    offset = 0

    while True:
        try:
            url = f"https://api.telegram.org/bot{token}/getUpdates?offset={offset}&timeout=20"
            res = requests.get(url, timeout=30).json()
            if not res.get("ok"):
                time.sleep(2)
                continue

            for upd in res.get("result", []):
                offset = upd["update_id"] + 1

                # Обработка callback_query от кнопок
                if "callback_query" in upd:
                    cb = upd["callback_query"]
                    cb_id = cb["id"]
                    data = cb.get("data", "")
                    chat_id = cb.get("message", {}).get("chat", {}).get("id")
                    answer_callback(cb_id, token)

                    if data == "cmd_status":
                        handle_status(chat_id, token)
                    elif data == "cmd_rotation":
                        handle_rotation(chat_id, token)
                    elif data == "cmd_logs":
                        handle_logs(chat_id, token)
                    elif data == "cmd_media":
                        handle_media(chat_id, token)
                    elif data == "cmd_learning":
                        handle_learning(chat_id, token)
                    elif data == "cmd_narrative":
                        handle_narrative(chat_id, token)
                    elif data == "cmd_treasury":
                        handle_treasury_cmd(chat_id, token)

                # Обработка входящего текста
                elif "message" in upd:
                    msg = upd["message"]
                    chat_id = msg.get("chat", {}).get("id")

                    if chat_id:
                        CHAT_FILE.write_text(str(chat_id))

                    # Перехват аудиофайлов для эфира
                    if "audio" in msg or ("document" in msg and msg.get("document", {}).get("mime_type", "").startswith("audio/")):
                        handle_audio_upload(msg, chat_id, token)
                        continue

                    text = msg.get("text", "").strip()

                    t_low = text.lower()
                    if "статус" in t_low or text == "/status":
                        handle_status(chat_id, token)
                    elif "ротаци" in t_low:
                        handle_rotation(chat_id, token)
                    elif "лог" in t_low:
                        handle_logs(chat_id, token)
                    elif "медиа" in t_low:
                        handle_media(chat_id, token)
                    elif "обучен" in t_low:
                        handle_learning(chat_id, token)
                    elif "нарратив" in t_low:
                        handle_narrative(chat_id, token)
                    elif text.startswith("/passport"):
                        handle_passport(text, chat_id, token)
                    elif text.startswith("/verify"):
                        handle_verify_cmd(text, chat_id, token)
                    elif text.startswith("/treasury") or "казна" in t_low:
                        handle_treasury_cmd(chat_id, token)
                    elif text.startswith("/promo"):
                        handle_media(chat_id, token)
                    else:
                        send_msg(chat_id, token, "🎛 <b>[ПУЛЬТ УПРАВЛЕНИЯ ТЧ-20]</b>\nВыберите требуемый контур:")

        except Exception:
            time.sleep(2)

if __name__ == "__main__":
    main()
