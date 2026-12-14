import os
import sys
import time
import fcntl
import json
import socket
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta

# Принудительно IPv4 для стабильности в мобильных сетях Termux
_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(*args, **kwargs):
    res = _orig_getaddrinfo(*args, **kwargs)
    ipv4 = [r for r in res if r[0] == socket.AF_INET]
    return ipv4 if ipv4 else res
socket.getaddrinfo = _ipv4_getaddrinfo

sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)

LOCK_FILE = '/data/data/com.termux/files/usr/tmp/a18_router.lock'
lock_fd = open(LOCK_FILE, 'w')
try:
    fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    print("⚠️ Другой экземпляр A18 уже активен. Завершение работы.")
    sys.exit(0)


def load_env(path):
    if not os.path.exists(path):
        print(f"❌ Файл конфигурации не найден: {path}")
        sys.exit(1)
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env(os.path.expanduser('~/AntiVavilon/.env'))

REQUIRED_KEYS = ['BOT_TOKEN', 'TARGET_CHAT_ID', 'GEMINI_API_KEY']
for key in REQUIRED_KEYS:
    val = os.environ.get(key, '')
    if not val or val.startswith(('ваш_', 'ВСТАВЬТЕ_', 'СЮДА_')):
        print(f"❌ Ключ {key} не задан или оставлена заглушка в ~/AntiVavilon/.env")
        sys.exit(1)

BOT_TOKEN = os.environ['BOT_TOKEN']
TARGET_CHAT_ID = int(os.environ['TARGET_CHAT_ID'])
GEMINI_API_KEY = os.environ['GEMINI_API_KEY']

DATA_DIR = os.path.expanduser('~/AntiVavilon/data')
os.makedirs(DATA_DIR, exist_ok=True)
BUFFER_FILE = os.path.join(DATA_DIR, 'digest_buffer.json')


def tg_call(method, payload=None, timeout=35):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    data = json.dumps(payload).encode('utf-8') if payload is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode('utf-8'))


def send_msg(text):
    chunks = [text[i:i+3900] for i in range(0, len(text), 3900)] if len(text) > 4000 else [text]
    for chunk in chunks:
        try:
            tg_call("sendMessage", {"chat_id": TARGET_CHAT_ID, "text": chunk}, timeout=20)
        except Exception as e:
            print(f"⚠️ Ошибка отправки сообщения: {e}")


def load_buffer():
    if os.path.exists(BUFFER_FILE):
        try:
            with open(BUFFER_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_buffer(data):
    tmp_file = BUFFER_FILE + '.tmp'
    with open(tmp_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_file, BUFFER_FILE)


def generate_ai_analysis(posts_text):
    models = ["gemini-3.5-flash", "gemini-3.5-flash-lite"]
    prompt = (
        "Ты — старший штабной аналитик контура A18.SYSTEMS.\n"
        "Проведи жесткий фактологический синтез (Hard Truth), отсекая инфошум.\n\n"
        "Оформи строго по 4 пунктам:\n"
        "1. ⚙️ ТЕХНОЛОГИЧЕСКИЙ ПРОРЫВ И АРХИТЕКТУРА\n"
        "2. 💼 ВЕКТОР МОНЕТИЗАЦИИ И РЕСУРСЫ\n"
        "3. 🛡 БЕЗОПАСНОСТЬ И КОНТУР КОНТРОЛЯ\n"
        "4. 🎯 ШТАБНОЙ ВЫВОД И ДЕЙСТВИЕ (1-2 конкретных шага)\n\n"
        f"Входящие данные:\n{posts_text}"
    )
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}]
    }).encode('utf-8')

    last_error = ""
    for model_name in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
        for attempt in range(3):
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=45) as resp:
                    res_data = json.loads(resp.read().decode('utf-8'))
                    return res_data['candidates'][0]['content']['parts'][0]['text']
            except urllib.error.HTTPError as e:
                err_msg = e.read().decode('utf-8', errors='ignore')[:250]
                last_error = f"HTTP {e.code}: {err_msg}"
                if e.code in (429, 503):
                    time.sleep(2 * (attempt + 1))
                    continue
                break
            except Exception as e:
                last_error = str(e)
                time.sleep(1)
                continue

    return f"⚠️ Ошибка вызова нейроядра ({last_error})"


def send_digest(force=False):
    posts = load_buffer()
    if not posts and force:
        send_msg("📭 Буфер A18 пуст. Новых материалов нет.")
        return
    if not posts:
        return

    tz_kz = timezone(timedelta(hours=5))
    now_str = datetime.now(tz_kz).strftime("%Y-%m-%d %H:%M")
    send_msg(f"🧠 Запущен синтез A18 по {len(posts)} объектам...")

    raw_corpus = ""
    for idx, item in enumerate(posts, 1):
        raw_corpus += f"--- [Материал #{idx} | {item['time']}] ---\n{item['text']}\n\n"

    analysis = generate_ai_analysis(raw_corpus)
    report = f"⚔️ АНАЛИТИЧЕСКИЙ ОТЧЕТ ШТАБА A18\nВременная метка: {now_str}\n{'═' * 26}\n\n{analysis}"
    send_msg(report)

    if not analysis.startswith("⚠️"):
        save_buffer([])


def main():
    try:
        me = tg_call("getMe", timeout=15)
        username = me['result'].get('username', 'unknown')
        print(f"✓ Citadel A18: Bot API активен (@{username}), контур защищен.")
    except urllib.error.HTTPError as e:
        print(f"❌ BOT_TOKEN отклонён Telegram Bot API (HTTP {e.code}). Обновите BOT_TOKEN в ~/AntiVavilon/.env.")
        sys.exit(1)

    tz_kz = timezone(timedelta(hours=5))
    target_hours = {9, 14, 21}
    last_triggered_hour = None
    offset = 0

    while True:
        now = datetime.now(tz_kz)
        if now.hour in target_hours and now.minute == 0 and last_triggered_hour != now.hour:
            send_digest(force=False)
            last_triggered_hour = now.hour
        elif now.minute != 0:
            last_triggered_hour = None

        try:
            updates = tg_call("getUpdates", {"offset": offset, "timeout": 20}, timeout=30)
            for upd in updates.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message") or upd.get("channel_post") or {}
                chat_id = msg.get("chat", {}).get("id")
                text = (msg.get("text") or msg.get("caption") or "").strip()

                if chat_id != TARGET_CHAT_ID or not text:
                    continue

                if text == '/status':
                    posts = load_buffer()
                    send_msg(f"🟢 Узел A18 активен.\nВ очереди: {len(posts)} постов.\nСводки: 09:00, 14:00, 21:00.")
                elif text == '/digest':
                    send_digest(force=True)
                elif text == '/clear':
                    save_buffer([])
                    send_msg("🧹 Буфер очищен.")
                elif text.startswith('/'):
                    send_msg("Команды:\n/status — состояние узла\n/digest — запустить синтез\n/clear — очистить буфер")
                else:
                    now_str = datetime.now(tz_kz).strftime("%H:%M")
                    buf = load_buffer()
                    buf.append({"time": now_str, "text": text})
                    save_buffer(buf)
                    send_msg(f"📥 Материал зафиксирован [Очередь: {len(buf)}].")
        except Exception as e:
            print(f"⚠️ Сбой опроса getUpdates: {e}")
            time.sleep(3)


if __name__ == '__main__':
    main()
