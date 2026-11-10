#!/usr/bin/env python3
"""Локальная очередь Telegram-сообщений (Outbox pattern, atomic)."""
import os, sys, sqlite3, time, json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DB_FILE = BASE / "data" / "tg_queue.db"
DB_FILE.parent.mkdir(parents=True, exist_ok=True)
TOKEN_FILE = BASE / "data" / "bot_token.txt"
CHAT_ID = "1853566764"
MAX_ATTEMPTS = 5

try:
    import requests
    USE_REQUESTS = True
except ImportError:
    import urllib.request
    USE_REQUESTS = False


def init_db():
    with sqlite3.connect(DB_FILE, timeout=10) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                created_at REAL NOT NULL,
                attempts INTEGER DEFAULT 0,
                sent INTEGER DEFAULT 0
            )
        """)
        try:
            conn.execute("ALTER TABLE messages ADD COLUMN sent INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        conn.commit()


def push_message(text):
    """Быстро положить сообщение в очередь (0 мс ожидания сети)."""
    init_db()
    with sqlite3.connect(DB_FILE, timeout=10) as conn:
        conn.execute(
            "INSERT INTO messages (text, created_at) VALUES (?, ?)",
            (text, time.time())
        )
        conn.commit()


def send_raw_tg(token, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}
    if USE_REQUESTS:
        try:
            r = requests.post(url, json=payload, timeout=15)
            return r.status_code == 200
        except Exception:
            return False
    else:
        data = json.dumps(payload).encode()
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return resp.status == 200
        except Exception:
            return False


def flush_queue():
    """Атомарная отправка: захват (sent=0→1), отправка, удаление."""
    if not TOKEN_FILE.exists():
        return 0
    token = TOKEN_FILE.read_text().strip()
    init_db()

    sent_count = 0
    while True:
        msg_id = None
        text = None
        attempts = 0

        # 1. Атомарный захват одной записи
        with sqlite3.connect(DB_FILE, timeout=10) as conn:
            cur = conn.cursor()
            row = cur.execute(
                "SELECT id, text, attempts FROM messages WHERE sent = 0 ORDER BY id ASC LIMIT 1"
            ).fetchone()
            if not row:
                break
            msg_id, text, attempts = row
            claimed = cur.execute(
                "UPDATE messages SET sent = 1 WHERE id = ? AND sent = 0", (msg_id,)
            ).rowcount
            conn.commit()
            if claimed != 1:
                continue  # кто-то другой забрал

        # 2. Отправка вне транзакции
        ok = send_raw_tg(token, text)

        # 3. Обновление / удаление
        with sqlite3.connect(DB_FILE, timeout=10) as conn:
            cur = conn.cursor()
            if ok:
                cur.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
                sent_count += 1
            else:
                new_attempts = attempts + 1
                if new_attempts >= MAX_ATTEMPTS:
                    cur.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
                    print(f"[!] Сообщение {msg_id} удалено после {MAX_ATTEMPTS} попыток")
                else:
                    cur.execute(
                        "UPDATE messages SET attempts = ?, sent = 0 WHERE id = ?",
                        (new_attempts, msg_id)
                    )
            conn.commit()

    return sent_count


def get_stats():
    init_db()
    with sqlite3.connect(DB_FILE, timeout=10) as conn:
        total = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        failed = conn.execute(
            "SELECT COUNT(*) FROM messages WHERE attempts >= ?", (MAX_ATTEMPTS - 1,)
        ).fetchone()[0]
    return total, failed


if __name__ == "__main__":
    sent = flush_queue()
    total, failed = get_stats()
    print(f"[✓] Отправлено: {sent}, в очереди осталось: {total} (из них проблемных: {failed})")
