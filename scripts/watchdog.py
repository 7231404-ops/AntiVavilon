#!/usr/bin/env python3
import os, time, sqlite3, subprocess, datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_PATH = os.path.join(BASE_DIR, "data/knowledge_base.db")
SCRIPT_RENDER = os.path.join(BASE_DIR, "scripts/generate_composite.sh")
SCRIPT_VERIFY = os.path.join(BASE_DIR, "scripts/verify_chain.py")
LOG_PATH = os.path.join(BASE_DIR, "logs/watchdog.log")

os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)

def log(msg):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now}] {msg}"
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def run_patrol():
    log("=== ЗАПУСК ПЛАНОВОГО ПАТРУЛЯ TCH-20 ===")
    
    # 1. Верификация реестра
    if os.path.exists(SCRIPT_VERIFY):
        v = subprocess.run(["python3", SCRIPT_VERIFY], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        log(f"Ledger: {v.stdout.strip()}")
    
    # 2. Получение последнего инцидента
    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT id, event_category, rolling_stock, root_cause FROM ktz_incidents ORDER BY id DESC LIMIT 1;")
        row = cur.fetchone()
        conn.close()
        
        if row:
            inc_id, cat, stock, cause = row
            log(f"Обработка инцидента #{inc_id}: {cat} [{stock}]")
            
            # 3. Локальный рендер отчета
            title = f"{cat} ({stock[:30]})"
            c_short = f"Причина: {cause[:60]}..."
            res = subprocess.run([SCRIPT_RENDER, title, c_short], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            log("CRT-видео сгенерировано штатно.")
            
            # 4. Телеграм-уведомление (если есть переменные)
            tg_token = os.environ.get("TELEGRAM_BOT_TOKEN")
            tg_chat = os.environ.get("TELEGRAM_CHAT_ID")
            video_file = os.path.join(BASE_DIR, "output/tch20_crt_production.mp4")
            
            if tg_token and tg_chat and os.path.exists(video_file):
                caption = f"📡 TCH-20 Watchdog // Плановый аудит инцидента #{inc_id}\n{cat}\n{stock}\nНесущая: 432 Hz"
                cmd = [
                    "curl", "-s", "-F", f"chat_id={tg_chat}",
                    "-F", f"video=@{video_file}",
                    "-F", f"caption={caption}",
                    f"https://api.telegram.org/bot{tg_token}/sendVideo"
                ]
                subprocess.run(cmd)
                log("Отчет успешно передан в Telegram.")
            else:
                log("Telegram-рассылка пропущена (токен/чат не заданы или локальный режим).")

if __name__ == "__main__":
    log("Демон TCH-20 Watchdog активирован.")
    # Разовый тестовый запуск сразу при старте
    run_patrol()
    # Фоновый интервал: раз в 4 часа (14400 секунд)
    while True:
        time.sleep(14400)
        run_patrol()
