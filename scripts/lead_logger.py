#!/usr/bin/env python3
"""Единый логгер лидов: запись в a18_leads.db + TG-нотификация через Outbox."""
import os, sys, sqlite3, time
from pathlib import Path
from datetime import datetime

BASE = Path.home() / "AntiVavilon"
DB_FILE = BASE / "a18_leads.db"
DB_FILE.parent.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE / "scripts"))
from tg_queue import push_message


def init_db():
    with sqlite3.connect(DB_FILE, timeout=10) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                name TEXT,
                contact TEXT,
                tariff TEXT,
                status TEXT DEFAULT 'NEW',
                amount INTEGER DEFAULT 0,
                source TEXT
            )
        """)
        # Миграция: добавить amount / source, если таблица старая
        try:
            conn.execute("ALTER TABLE leads ADD COLUMN amount INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        try:
            conn.execute("ALTER TABLE leads ADD COLUMN source TEXT")
        except sqlite3.OperationalError:
            pass
        conn.commit()


def log_lead(name, contact, tariff="", amount=0, source="manual", chat_id=None):
    """Записать лид + уведомить TG. Возвращает (lead_id, tariff)."""
    init_db()

    with sqlite3.connect(DB_FILE, timeout=10) as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO leads (name, contact, tariff, amount, source, status) "
            "VALUES (?, ?, ?, ?, ?, 'NEW')",
            (name, contact, tariff, amount, source)
        )
        lead_id = cur.lastrowid
        conn.commit()

    # Уведомление в TG через Outbox (не блокирует)
    try:
        amount_str = f"{amount:,} ₸".replace(",", " ") if amount else "—"
        text = (
            f"🟢 <b>Новый лид #{lead_id}</b>\n"
            f"👤 {name or '—'}\n"
            f"📞 {contact or '—'}\n"
            f"🛠 {tariff or '—'}\n"
            f"💰 <b>{amount_str}</b>\n"
            f"📍 {source}\n"
            f"🕐 {datetime.now().strftime('%d.%m %H:%M')}"
        )
        # chat_id поддерживается, но tg_queue пока хардкодит CHAT_ID
        push_message(text)
    except Exception as e:
        print(f"[!] TG notify failed (lead сохранён): {e}")

    return lead_id, tariff


def get_recent_leads(limit=10):
    """Последние лиды (для дашборда)."""
    init_db()
    with sqlite3.connect(DB_FILE, timeout=10) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(r) for r in conn.execute(
            "SELECT * FROM leads ORDER BY id DESC LIMIT ?", (limit,)
        )]


if __name__ == "__main__":
    # CLI-тест
    lid, tar = log_lead(
        name="Тест CLI",
        contact="@test_user",
        tariff="Тестовая услуга",
        amount=8900,
        source="cli_test"
    )
    print(f"[✓] Лид #{lid} записан, уведомление в очереди")
