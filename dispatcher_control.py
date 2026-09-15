#!/usr/bin/env python3
import env_loader
import os
from pathlib import Path
import sqlite3
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HOME = Path.home()
ROOT = HOME / "AntiVavilon"

CORE_DB = ROOT / "data" / "mustang_depot.db"
LEGACY_DB = ROOT / "mustang_depot.db"
SALES_DB = ROOT / "sales_crm.db"
CONTENT_DB = ROOT / "content.db"
PLAYLIST = ROOT / "data" / "radio_grid.m3u"

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()


def connect_readonly(path):
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def scalar(con, sql, default=0):
    try:
        row = con.execute(sql).fetchone()
        return row[0] if row and row[0] is not None else default
    except sqlite3.Error:
        return default


def money(value):
    try:
        return f"{float(value):,.0f}".replace(",", " ")
    except (TypeError, ValueError):
        return "0"


def radio_status():
    if not PLAYLIST.is_file():
        return 0, 0

    tracks = []
    for line in PLAYLIST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            tracks.append(Path(line))

    ready = sum(1 for track in tracks if track.is_file() and track.stat().st_size > 0)
    return len(tracks), ready


def send_telegram(text):
    token_valid = (
        bool(BOT_TOKEN)
        and BOT_TOKEN.isascii()
        and ":" in BOT_TOKEN
        and BOT_TOKEN.split(":", 1)[0].isdigit()
    )
    chat_valid = bool(CHAT_ID) and CHAT_ID.lstrip("-").isdigit()

    if not token_valid or not chat_valid:
        print("⚠️ Telegram не настроен: токен или CHAT_ID отсутствует/некорректен.")
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    body = urlencode({
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
    }).encode("utf-8")

    try:
        request = Request(url, data=body, method="POST")
        with urlopen(request, timeout=15) as response:
            return response.status == 200
    except Exception as exc:
        print(f"❌ Ошибка Telegram: {exc}")
        return False


def generate_report():
    with connect_readonly(CORE_DB) as core:
        acts = scalar(core, "SELECT COUNT(*) FROM acts")
        clients = scalar(core, "SELECT COUNT(*) FROM clients")
        deals = scalar(core, "SELECT COUNT(*) FROM deals")
        deal_amount = scalar(core, "SELECT COALESCE(SUM(amount), 0) FROM deals")
        enterprises = scalar(core, "SELECT COUNT(*) FROM enterprises")
        pipeline = scalar(core, "SELECT COUNT(*) FROM pipeline")
        pipeline_potential = scalar(
            core,
            "SELECT COALESCE(SUM(CAST(potential AS REAL)), 0) FROM pipeline"
        )
        events = scalar(core, "SELECT COUNT(*) FROM event_log")

    with connect_readonly(LEGACY_DB) as legacy:
        legacy_deals = scalar(legacy, "SELECT COUNT(*) FROM deals")
        legacy_amount = scalar(
            legacy,
            "SELECT COALESCE(SUM(amount), 0) FROM deals"
        )
        fuel_logs = scalar(legacy, "SELECT COUNT(*) FROM fuel_logs")

    with connect_readonly(SALES_DB) as sales:
        crm_clients = scalar(sales, "SELECT COUNT(*) FROM clients")

    with connect_readonly(CONTENT_DB) as content:
        broadcasts = scalar(content, "SELECT COUNT(*) FROM broadcast_history")
        episodes = scalar(content, "SELECT COUNT(*) FROM episodes")
        tasks = scalar(content, "SELECT COUNT(*) FROM tasks")
        theater_staff = scalar(content, "SELECT COUNT(*) FROM theater_labor")

    radio_total, radio_ready = radio_status()
    radio_icon = "🟢" if radio_total > 0 and radio_ready == radio_total else "🔴"

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    report = f"""
A18.SYSTEMS — РЕАЛЬНЫЙ ДИСПЕТЧЕРСКИЙ СРЕЗ
Время: {timestamp}

🐎 MUSTANG CORE
• Предприятий: {enterprises}
• Клиентов: {clients}
• Актов: {acts}
• Сделок: {deals}
• Сумма сделок: {money(deal_amount)} ₸
• Позиций воронки: {pipeline}
• Потенциал воронки: {money(pipeline_potential)} ₸
• Событий аудита: {events}

📦 АРХИВНЫЙ КОММЕРЧЕСКИЙ КОНТУР
• Сделок: {legacy_deals}
• Сумма: {money(legacy_amount)} ₸
• Топливных записей: {fuel_logs}

📇 SALES CRM
• Клиентов: {crm_clients}

📻 МЕДИАКОНТУР
• Радио: {radio_icon} {radio_ready}/{radio_total} треков готовы
• История эфира: {broadcasts}
• Эпизодов: {episodes}
• Задач: {tasks}
• Участников театра: {theater_staff}
""".strip()

    print("=" * 58)
    print(report)
    print("=" * 58)

    telegram_report = (
        "<b>A18.SYSTEMS — ДИСПЕТЧЕРСКИЙ СРЕЗ</b>\n"
        f"<i>{timestamp}</i>\n\n"
        "<b>🐎 MUSTANG CORE</b>\n"
        f"• Предприятий: <code>{enterprises}</code>\n"
        f"• Клиентов: <code>{clients}</code>\n"
        f"• Актов: <code>{acts}</code>\n"
        f"• Сделок: <code>{deals}</code>\n"
        f"• Сумма: <b>{money(deal_amount)} ₸</b>\n"
        f"• Воронка: <code>{pipeline}</code>\n"
        f"• Потенциал: <b>{money(pipeline_potential)} ₸</b>\n"
        f"• Событий: <code>{events}</code>\n\n"
        "<b>📦 Архивный контур</b>\n"
        f"• Сделок: <code>{legacy_deals}</code>\n"
        f"• Сумма: <b>{money(legacy_amount)} ₸</b>\n"
        f"• Топливных записей: <code>{fuel_logs}</code>\n\n"
        "<b>📻 Медиаконтур</b>\n"
        f"• Радио: {radio_icon} <b>{radio_ready}/{radio_total}</b>\n"
        f"• Эпизодов: <code>{episodes}</code>\n"
        f"• Задач: <code>{tasks}</code>"
    )

    if send_telegram(telegram_report):
        print("✅ Отчёт отправлен в Telegram.")


if __name__ == "__main__":
    generate_report()