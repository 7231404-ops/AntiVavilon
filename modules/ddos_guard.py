import time
import sqlite3
from collections import defaultdict
from pathlib import Path

DB_PATH = Path.home() / "AntiVavilon/antivavilon.db"
MAX_REQUESTS_PER_MINUTE = 10
BAN_DURATION_SECONDS = 900  # 15 минут

request_history = defaultdict(list)
banned_tokens = {}

def is_rate_limited(token: str) -> tuple[bool, str]:
    now = time.time()
    
    # 1. Проверка временного бана в памяти
    if token in banned_tokens:
        ban_expiry = banned_tokens[token]
        if now < ban_expiry:
            remaining = int(ban_expiry - now)
            return True, f"Token temporarily banned for rate-limit abuse. Try again in {remaining}s."
        else:
            del banned_tokens[token]
            # Восстановление активности в БД
            try:
                with sqlite3.connect(DB_PATH, timeout=5) as conn:
                    conn.execute("UPDATE clients SET is_active = 1 WHERE token = ?", (token,))
                    conn.commit()
            except Exception:
                pass

    # 2. Скользящее окно: очистка запросов старше 60 секунд
    history = [t for t in request_history[token] if now - t < 60]
    history.append(now)
    request_history[token] = history

    # 3. Фиксация превышения лимита
    if len(history) > MAX_REQUESTS_PER_MINUTE:
        banned_tokens[token] = now + BAN_DURATION_SECONDS
        try:
            with sqlite3.connect(DB_PATH, timeout=5) as conn:
                conn.execute("UPDATE clients SET is_active = 0 WHERE token = ?", (token,))
                conn.commit()
        except Exception:
            pass
        return True, f"Rate limit exceeded (max {MAX_REQUESTS_PER_MINUTE} req/min). Token deactivated for 15m."

    return False, ""
