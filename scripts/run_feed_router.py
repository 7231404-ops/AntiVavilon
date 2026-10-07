import asyncio
import os
import sys
import time
import fcntl
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta
from telethon import TelegramClient, events
from telethon.sessions import MemorySession

LOCK_FILE = '/data/data/com.termux/files/usr/tmp/a18_router.lock'
lock_fd = open(LOCK_FILE, 'w')
try:
    fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    print("⚠️ Другой экземпляр A18 уже активен. Завершение работы.")
    sys.exit(0)

API_ID = 39033823
API_HASH = "fc86a93c65224a3f2d2b327ccc8323fa"
BOT_TOKEN = "REDACTED_TG_TOKEN"
TARGET_CHAT_ID = 1853566764

GEMINI_API_KEY = "AQ.Ab8RN6JfbAa7diS4VXhx2c7i0TC592QBtXh_muk7b6vgCbUKSg"

DATA_DIR = os.path.expanduser('~/AntiVavilon/data')
os.makedirs(DATA_DIR, exist_ok=True)
BUFFER_FILE = os.path.join(DATA_DIR, 'digest_buffer.json')

def load_buffer():
    if os.path.exists(BUFFER_FILE):
        try:
            with open(BUFFER_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_buffer(data):
    with open(BUFFER_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def generate_ai_analysis_sync(posts_text):
    models = ["gemini-3.8-flash", "gemini-3.8-flash-lite"]
    
    prompt = f"""
Ты — старший штабной аналитик и промпт-инженер контура Citadel A18.
Перед тобой оперативная информация от командира Сергея Петровича.
Проведи жесткий фактологический синтез (Hard Truth), полностью отсекая инфошум.

Оформи строго по 4 пунктам:
1. ⚙️ ТЕХНОЛОГИЧЕСКИЙ ПРОРЫВ И АРХИТЕКТУРА (Факты, кремний, алгоритмы)
2. 💼 ВЕКТОР МОНЕТИЗАЦИИ И РЕСУРСЫ (БИН, ТОО, рыночные бреши, формулы монетизации)
3. 🛡 БЕЗОПАСНОСТЬ И КОНТУР КОНТРОЛЯ (Риски утечек, агенты вне контроля)
4. 🎯 ШТАБНОЙ ВЫВОД И ДЕЙСТВИЕ (1-2 конкретных шага)

Входящие данные:
{posts_text}
"""
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}]
    }).encode('utf-8')

    last_error = ""

    for model_name in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
        
        for attempt in range(3):
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json"}
            )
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

    return f"⚠️ Ошибка вызова нейроядра после перебора резервных моделей ({last_error})"

async def send_digest(bot, force=False):
    posts = load_buffer()
    if not posts and force:
        await bot.send_message(TARGET_CHAT_ID, "📭 Буфер A18 пуст. Новых материалов нет.")
        return
    if not posts:
        return

    tz_kz = timezone(timedelta(hours=5))
    now_str = datetime.now(tz_kz).strftime("%Y-%m-%d %H:%M")

    await bot.send_message(TARGET_CHAT_ID, f"🧠 Запущен глубокий синтез A18 по {len(posts)} объектам...")

    raw_corpus = ""
    for idx, item in enumerate(posts, 1):
        raw_corpus += f"--- [Материал #{idx} | {item['time']}] ---\n{item['text']}\n\n"

    analysis = await asyncio.to_thread(generate_ai_analysis_sync, raw_corpus)

    report = f"⚔️ **АНАЛИТИЧЕСКИЙ ОТЧЕТ ШТАБА A18**\nВременная метка: {now_str}\n"
    report += "═" * 26 + "\n\n"
    report += analysis

    if len(report) > 4000:
        for chunk in [report[i:i+3900] for i in range(0, len(report), 3900)]:
            await bot.send_message(TARGET_CHAT_ID, chunk)
    else:
        await bot.send_message(TARGET_CHAT_ID, report)

    save_buffer([])

async def scheduler_loop(bot):
    tz_kz = timezone(timedelta(hours=5))
    target_hours = {9, 14, 21}
    last_triggered_hour = None

    while True:
        now = datetime.now(tz_kz)
        if now.hour in target_hours and now.minute == 0 and last_triggered_hour != now.hour:
            await send_digest(bot)
            last_triggered_hour = now.hour
        elif now.minute != 0:
            last_triggered_hour = None
        await asyncio.sleep(25)

async def main():
    bot = TelegramClient(os.path.expanduser("~/AntiVavilon/data/bot_session"), API_ID, API_HASH)
    await bot.start(bot_token=BOT_TOKEN)
    print("✓ Citadel A18: активен отказоустойчивый контур с автоповтором и fallback-моделями.")

    asyncio.create_task(scheduler_loop(bot))

    @bot.on(events.NewMessage(chats=TARGET_CHAT_ID))
    async def incoming_handler(event):
        text = event.raw_text.strip()

        if not text or text.startswith(('📥', '⚔️', '🟢', '🧹', '⚠️', '🧠')):
            return

        if text == '/status':
            posts = load_buffer()
            await event.respond(f"🟢 Узел A18 активен.\nВ очереди: {len(posts)} постов.\nСводки: 09:00, 14:00, 21:00.")
        elif text == '/digest':
            await send_digest(bot, force=True)
        elif text == '/clear':
            save_buffer([])
            await event.respond("🧹 Буфер очищен.")
        elif text.startswith('/'):
            await event.respond("Команды:\n/status — состояние узла\n/digest — запустить синтез\n/clear — очистить буфер")
        else:
            tz_kz = timezone(timedelta(hours=5))
            now_str = datetime.now(tz_kz).strftime("%H:%M")
            buffer = load_buffer()
            buffer.append({
                "time": now_str,
                "text": text
            })
            save_buffer(buffer)
            await event.respond(f"📥 Материал зафиксирован [Очередь: {len(buffer)}].")

    await bot.run_until_disconnected()

if __name__ == '__main__':
    asyncio.run(main())
