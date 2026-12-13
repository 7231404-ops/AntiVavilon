#!/usr/bin/env python3
"""Admin-only MCP fuel audit and quota control, attached to the existing bot poller."""
from __future__ import annotations

import hashlib
import html
import io
import json
import logging
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("A18_CORE_DB", "/data/data/com.termux/files/home/AntiVavilon/a18_core.db"))
TZ = ZoneInfo("Asia/Qostanay")
SERVICE_ROOT = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "var" / "service"
LOG_PATH = ROOT / "logs" / "mesh_control_bot.log"
logging.basicConfig(filename=LOG_PATH, level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")


def load_config() -> dict[str, str]:
    values: dict[str, str] = {}
    for path in (ROOT / ".env", ROOT / "client.env", ROOT / ".control_channel.env"):
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip().strip("\"'")
    values.update({key: value for key, value in os.environ.items() if value})
    return values


def bot_credentials() -> tuple[str, int]:
    cfg = load_config()
    token = cfg.get("TELEGRAM_BOT_TOKEN") or cfg.get("BOT_TOKEN", "")
    chat = cfg.get("ADMIN_CHAT_ID") or cfg.get("TELEGRAM_CHAT_ID") or cfg.get("TARGET_CHAT_ID", "")
    if not token or not chat:
        raise RuntimeError("Telegram bot token or admin chat_id is not configured")
    return token, int(chat)


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_control_tables(conn: sqlite3.Connection) -> None:
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS mesh_control_report_slots (
        slot_key TEXT PRIMARY KEY, status TEXT NOT NULL, updated_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS mesh_control_report_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT, slot_key TEXT NOT NULL,
        event TEXT NOT NULL, created_at TEXT NOT NULL, detail TEXT
    );
    CREATE TABLE IF NOT EXISTS mesh_control_key_events (
        event_id TEXT PRIMARY KEY, key_id TEXT NOT NULL, action TEXT NOT NULL,
        units INTEGER NOT NULL, balance_after INTEGER NOT NULL,
        actor_chat_id TEXT NOT NULL, created_at TEXT NOT NULL
    );
    CREATE TRIGGER IF NOT EXISTS mesh_control_key_events_no_update
    BEFORE UPDATE ON mesh_control_key_events BEGIN
        SELECT RAISE(ABORT, 'mesh_control_key_events is append-only');
    END;
    CREATE TRIGGER IF NOT EXISTS mesh_control_key_events_no_delete
    BEFORE DELETE ON mesh_control_key_events BEGIN
        SELECT RAISE(ABORT, 'mesh_control_key_events is append-only');
    END;
    """)


def service_state(name: str) -> str:
    sv = shutil.which("sv") or str(SERVICE_ROOT.parent.parent / "bin" / "sv")
    try:
        out = subprocess.run([sv, "status", str(SERVICE_ROOT / name)],
                             capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return "UNKNOWN"
    return "RUNNING" if out.startswith("run:") else "DOWN" if out.startswith(("down:", "fail:")) else "UNKNOWN"


def cloudflared_states() -> str:
    names = sorted(p.name for p in SERVICE_ROOT.iterdir()
                   if p.is_dir() and p.name.startswith("cloudflared")) if SERVICE_ROOT.is_dir() else []
    if not names:
        return "UNKNOWN (no cloudflared* runit services found)"
    return " · ".join(f"{name} {service_state(name)}" for name in names)


def db_month() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


def key_balances(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT key_id, client_name, tier, monthly_limit, used_count, reset_month, is_active "
        "FROM api_keys ORDER BY client_name, key_id"
    ).fetchall()
    result = []
    for row in rows:
        used = int(row["used_count"] or 0) if row["reset_month"] == db_month() else 0
        result.append({
            "key_id": row["key_id"], "name": row["client_name"] or "client",
            "tier": row["tier"] or "custom", "balance": max(0, int(row["monthly_limit"] or 0) - used),
            "active": bool(row["is_active"]),
        })
    return result


def summarize(conn: sqlite3.Connection, start: datetime, end: datetime) -> dict:
    start_utc = start.astimezone(timezone.utc).isoformat(timespec="microseconds")
    end_utc = end.astimezone(timezone.utc).isoformat(timespec="microseconds")
    checked = overrun = 0.0
    last_audit = None
    for row in conn.execute(
        "SELECT ts_utc, result_json, sha256_proof FROM audit_ledger "
        "WHERE ts_utc >= ? AND ts_utc <= ? ORDER BY ts_utc", (start_utc, end_utc)
    ):
        try:
            result = json.loads(row["result_json"] or "{}")
        except (TypeError, json.JSONDecodeError):
            continue
        if result.get("status") == "ok":
            checked += 1
            try:
                overrun += max(0.0, float(result.get("overrun_liters", 0)))
            except (TypeError, ValueError):
                pass
        if row["sha256_proof"]:
            last_audit = (row["ts_utc"], row["sha256_proof"])

    billed: dict[str, int] = {}
    loss_kzt = 0.0
    last_billing = None
    for row in conn.execute(
        "SELECT timestamp, key_id, units_charged, checkpoint_sha256, result_json "
        "FROM billing_ledger WHERE timestamp >= ? AND timestamp <= ? ORDER BY timestamp",
        (start_utc, end_utc),
    ):
        key_id = row["key_id"]
        billed[key_id] = billed.get(key_id, 0) + int(row["units_charged"] or 0)
        try:
            loss_kzt += float(json.loads(row["result_json"] or "{}").get("total_loss_kzt", 0) or 0)
        except (TypeError, ValueError, json.JSONDecodeError):
            pass
        if row["checkpoint_sha256"]:
            last_billing = (row["timestamp"], row["checkpoint_sha256"])
    checkpoints = [item for item in (last_audit, last_billing) if item]
    last_sha = max(checkpoints, key=lambda item: item[0])[1] if checkpoints else "нет данных"
    balance_rows = key_balances(conn)
    balances = {item["key_id"]: item["balance"] for item in balance_rows}
    names = {item["key_id"]: item["name"] for item in balance_rows}
    by_key = [
        f"{html.escape(names.get(kid, 'client'))} "
        f"[{html.escape((kid or '')[:8])}]: списано {units}, остаток {balances.get(kid, 0)}"
        for kid, units in sorted(billed.items())
    ]
    return {"checked": int(checked), "overrun": round(overrun, 2),
            "loss_kzt": round(loss_kzt, 2), "last_sha": last_sha,
            "key_lines": by_key or ["Списаний нет"]}


def slot_times(now: datetime) -> tuple[datetime, datetime, datetime]:
    local = now.astimezone(TZ)
    hour = max((h for h in (8, 14, 20) if h <= local.hour), default=20)
    slot_day = local.date() if hour <= local.hour else (local - timedelta(days=1)).date()
    slot = datetime.combine(slot_day, datetime.min.time(), TZ).replace(hour=hour)
    previous = slot - timedelta(hours=12 if hour == 8 else 6)
    day_start = local.replace(hour=0, minute=0, second=0, microsecond=0)
    return slot, day_start, previous


def _report_text() -> str:
    now = datetime.now(TZ)
    slot, day_start, interval_start = slot_times(now)
    with connect() as conn:
        init_control_tables(conn)
        day = summarize(conn, day_start, now)
        interval = summarize(conn, interval_start, now)
        balances = key_balances(conn)
    def section(title: str, data: dict) -> str:
        return (
            f"<b>{title}</b>\nСмен: {data['checked']} | Перерасход: {data['overrun']:.2f} л | "
            f"Потери: {data['loss_kzt']:.2f} KZT\n" + "\n".join("• " + s for s in data["key_lines"]) +
            f"\nSHA-256: <code>{html.escape(data['last_sha'])}</code>"
        )
    balance_lines = [
        f"{html.escape(k['name'])} [{html.escape((k['key_id'] or '')[:8])}]: "
        f"{k['balance']} ({'active' if k['active'] else 'inactive'})"
        for k in balances
    ]
    services = f"webhook_crm {service_state('webhook_crm')} · {cloudflared_states()}"
    return (
        f"<b>A18 Mesh report · {slot:%Y-%m-%d %H:%M %Z}</b>\n"
        f"{section('Текущие сутки', day)}\n\n{section('Последний интервал', interval)}\n\n"
        f"<b>Остатки ключей</b>\n" + ("\n".join(balance_lines) or "Ключей нет") +
        f"\n<b>Сервисы:</b> {services}"
    )


def _status_text() -> str:
    db_state = "OK"
    try:
        with connect() as conn:
            conn.execute("SELECT 1 FROM api_keys LIMIT 1").fetchone()
    except sqlite3.Error:
        db_state = "ERROR"
    return (f"<b>Fuel audit:</b> {db_state}\n"
            f"<b>webhook_crm:</b> {service_state('webhook_crm')}\n"
            f"<b>cloudflared*:</b> {cloudflared_states()}")


def _synthesize_mp3(text: str) -> bytes | None:
    plain = re.sub(r"<[^>]*>", " ", text)
    plain = html.unescape(plain)
    plain = re.sub(r"[\\*_`#>]+", " ", plain)
    plain = re.sub(r"\s+", " ", plain).strip()
    espeak = shutil.which("espeak-ng")
    ffmpeg = shutil.which("ffmpeg")
    with tempfile.TemporaryDirectory(prefix="mesh-report-") as temp:
        wav, mp3 = Path(temp) / "report.wav", Path(temp) / "report.mp3"
        if espeak and ffmpeg:
            try:
                subprocess.run([espeak, "-v", "ru", "-s", "145", "-w", str(wav), plain],
                               check=True, timeout=45, capture_output=True)
                subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(wav),
                                "-codec:a", "libmp3lame", "-q:a", "5", str(mp3)],
                               check=True, timeout=45, capture_output=True)
                return mp3.read_bytes()
            except (OSError, subprocess.SubprocessError):
                pass
        edge_tts = shutil.which("edge-tts")
        if edge_tts:
            try:
                subprocess.run([edge_tts, "--voice", "ru-RU-SvetlanaNeural", "--text", plain,
                                "--write-media", str(mp3)], check=True, timeout=60, capture_output=True)
                return mp3.read_bytes()
            except (OSError, subprocess.SubprocessError):
                pass
    return None


def register_handlers(bot, admin_chat_id: int) -> None:
    def authorized(message) -> bool:
        return bool(message.chat and message.chat.id == int(admin_chat_id))

    @bot.message_handler(commands=["report"])
    def command_report(message):
        if not authorized(message):
            return
        text = _report_text()
        bot.send_message(message.chat.id, text[:4000], parse_mode="HTML")
        audio = _synthesize_mp3(text)
        if audio:
            stream = io.BytesIO(audio)
            stream.name = "mesh_report.mp3"
            bot.send_voice(message.chat.id, stream, caption="Голосовая сводка A18")
        else:
            bot.send_message(message.chat.id, "Локальный TTS недоступен; сводка отправлена текстом.")

    @bot.message_handler(commands=["keys"])
    def command_keys(message):
        if not authorized(message):
            return
        with connect() as conn:
            rows = key_balances(conn)
        lines = [f"{html.escape(x['name'])} · {x['tier']} · key_id {html.escape((x['key_id'] or '')[:12])} · остаток {x['balance']} · {'active' if x['active'] else 'inactive'}" for x in rows]
        bot.send_message(message.chat.id, "<b>Квоты API</b>\n" + ("\n".join(lines) or "Ключей нет"), parse_mode="HTML")

    @bot.message_handler(commands=["issue_key"])
    def command_issue_key(message):
        if not authorized(message):
            return
        parts = (message.text or "").split()
        if len(parts) < 3:
            bot.reply_to(message, "Формат: /issue_key <name> <quota>")
            return
        try:
            quota = int(parts[-1])
            if quota < 1:
                raise ValueError
        except ValueError:
            bot.reply_to(message, "quota должен быть целым числом больше нуля.")
            return
        name = " ".join(parts[1:-1])[:120]
        api_key = secrets.token_urlsafe(32)
        key_id = hashlib.sha256(api_key.encode()).hexdigest()[:24]
        now = datetime.now(timezone.utc).isoformat()
        event_id = f"issue:{message.chat.id}:{message.message_id}"
        with connect() as conn:
            init_control_tables(conn)
            conn.execute("BEGIN IMMEDIATE")
            if conn.execute("SELECT 1 FROM mesh_control_key_events WHERE event_id=?", (event_id,)).fetchone():
                conn.rollback()
                bot.reply_to(message, "Команда уже обработана.")
                return
            conn.execute(
                "INSERT INTO api_keys (api_key, client_name, tier, monthly_limit, used_count, reset_month, key_id, is_active) VALUES (?, ?, 'client', ?, 0, ?, ?, 1)",
                (api_key, name, quota, datetime.now(timezone.utc).strftime("%Y-%m"), key_id),
            )
            conn.execute(
                "INSERT INTO mesh_control_key_events VALUES (?, ?, 'issue', ?, ?, ?, ?)",
                (event_id, key_id, quota, quota, str(message.chat.id), now),
            )
        logging.info("key issued key_id=%s quota=%d actor=%s", key_id, quota, message.chat.id)
        bot.send_message(message.chat.id, f"Ключ для <b>{html.escape(name)}</b> выпущен.\nkey_id: <code>{key_id}</code>\nAPI key (показывается один раз):\n<code>{html.escape(api_key)}</code>", parse_mode="HTML")

    @bot.message_handler(commands=["topup"])
    def command_topup(message):
        if not authorized(message):
            return
        parts = (message.text or "").split()
        if len(parts) != 3:
            bot.reply_to(message, "Формат: /topup <key_id> <units>")
            return
        key_id = parts[1]
        try:
            units = int(parts[2])
            if units < 1:
                raise ValueError
        except ValueError:
            bot.reply_to(message, "units должен быть целым числом больше нуля.")
            return
        event_id = f"topup:{message.chat.id}:{message.message_id}"
        now = datetime.now(timezone.utc).isoformat()
        with connect() as conn:
            init_control_tables(conn)
            conn.execute("BEGIN IMMEDIATE")
            if conn.execute("SELECT 1 FROM mesh_control_key_events WHERE event_id=?", (event_id,)).fetchone():
                conn.rollback()
                bot.reply_to(message, "Пополнение уже обработано.")
                return
            row = conn.execute("SELECT monthly_limit, used_count, reset_month FROM api_keys WHERE key_id=?", (key_id,)).fetchone()
            if not row:
                conn.rollback()
                bot.reply_to(message, "key_id не найден.")
                return
            used = int(row["used_count"] or 0) if row["reset_month"] == db_month() else 0
            new_limit = int(row["monthly_limit"] or 0) + units
            balance = new_limit - used
            conn.execute("UPDATE api_keys SET monthly_limit=?, used_count=?, reset_month=? WHERE key_id=?", (new_limit, used, db_month(), key_id))
            conn.execute("INSERT INTO mesh_control_key_events VALUES (?, ?, 'topup', ?, ?, ?, ?)", (event_id, key_id, units, balance, str(message.chat.id), now))
        logging.info("quota topped up key_id=%s units=%d actor=%s", key_id, units, message.chat.id)
        bot.send_message(message.chat.id, f"Баланс {key_id[:12]} пополнен на {units}; остаток {balance}.")


def scheduled_report() -> int:
    from telebot import TeleBot
    token, chat_id = bot_credentials()
    now = datetime.now(TZ)
    slot, _day, _interval = slot_times(now)
    slot_key = slot.isoformat(timespec="minutes")
    with connect() as conn:
        init_control_tables(conn)
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT status, updated_at FROM mesh_control_report_slots WHERE slot_key=?", (slot_key,)).fetchone()
        fresh_sending = False
        if row and row["status"] == "sending":
            try:
                fresh_sending = datetime.now(timezone.utc) - datetime.fromisoformat(row["updated_at"]) < timedelta(minutes=15)
            except (TypeError, ValueError):
                pass
        if row and (row["status"] == "sent" or fresh_sending):
            conn.commit()
            logging.info("scheduled report deduped slot=%s", slot_key)
            return 0
        conn.execute(
            "INSERT INTO mesh_control_report_slots VALUES (?, 'sending', ?) "
            "ON CONFLICT(slot_key) DO UPDATE SET status='sending', updated_at=excluded.updated_at",
            (slot_key, datetime.now(timezone.utc).isoformat()),
        )
        conn.execute("INSERT INTO mesh_control_report_log (slot_key,event,created_at,detail) VALUES (?, 'attempt_started', ?, '')", (slot_key, datetime.now(timezone.utc).isoformat()))
    try:
        TeleBot(token).send_message(chat_id, _report_text()[:4000], parse_mode="HTML")
        status, detail = "sent", "telegram accepted"
    except Exception as exc:
        status, detail = "failed", str(exc)[:500]
    with connect() as conn:
        conn.execute("UPDATE mesh_control_report_slots SET status=?, updated_at=? WHERE slot_key=?", (status, datetime.now(timezone.utc).isoformat(), slot_key))
        conn.execute("INSERT INTO mesh_control_report_log (slot_key,event,created_at,detail) VALUES (?, ?, ?, ?)", (slot_key, status, datetime.now(timezone.utc).isoformat(), detail))
    logging.info("scheduled report %s slot=%s detail=%s", status, slot_key, detail)
    return 0 if status == "sent" else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--scheduled"]:
        raise SystemExit(scheduled_report())
    raise SystemExit("usage: mesh_control_bot.py --scheduled")
