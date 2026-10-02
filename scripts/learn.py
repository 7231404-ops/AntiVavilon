#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
learn.py — память системы и еженедельный обучающий отчёт.

Этап 1: ежедневный снимок состояния + недельная сводка.
Этап 2 (заготовка): каталог решений в config/solutions_catalog.json.
Этап 3 (заготовка): журнал эффективности автофиксов.

Запуск:
    python3 scripts/learn.py            # обычный режим
    python3 scripts/learn.py --weekly   # принудительно отправить недельный отчёт
"""

import os
import sys
import json
import sqlite3
import datetime
import requests
from collections import Counter
from pathlib import Path

BASE = Path("/data/data/com.termux/files/home/AntiVavilon")
DB = BASE / "antivavilon.db"
MEMORY_DIR = BASE / "reports" / "memory"
WEEKLY_FILE = BASE / "reports" / "weekly_learning_report.txt"
CATALOG = BASE / "config" / "solutions_catalog.json"
EFFECTIVENESS = BASE / "reports" / "memory" / "effectiveness.jsonl"

MEMORY_DIR.mkdir(parents=True, exist_ok=True)
CATALOG.parent.mkdir(parents=True, exist_ok=True)

CHAT_ID = "1853566764"


def get_secret(key):
    env = BASE / ".env"
    if not env.exists():
        return ""
    with open(env, encoding="utf-8") as f:
        for line in f:
            if line.startswith(key + "="):
                return line.strip().split("=", 1)[1].strip("\"'")
    return ""


def classify_cause(cause: str) -> str:
    """Превратить текст причины в категорию."""
    if not cause:
        return "UNKNOWN"
    c = cause.lower()
    if any(k in c for k in ("схем", "schema", "таблиц", "table", "column", "колонк")):
        return "SCHEMA_MISSING"
    if any(k in c for k in ("демон", "служб", "daemon", "service", "процесс")):
        return "SERVICE_DOWN"
    if any(k in c for k in ("token", "токен", ".env")):
        return "TOKEN_NOT_FOUND"
    if any(k in c for k in ("база", "database", "sqlite", "integrity")):
        return "DB_INTEGRITY"
    if any(k in c for k in ("диск", "disk", "место", "space")):
        return "DISK_FULL"
    return "OTHER"


def fetch_day(date_str: str):
    """События evidence_reports за один день (по UTC)."""
    with sqlite3.connect(DB) as conn:
        rows = conn.execute("""
            SELECT timestamp, node_type, status, proof_level, fact, cause,
                   COALESCE(severity, 'INFO')
            FROM evidence_reports
            WHERE timestamp LIKE ?
            ORDER BY id
        """, (f"{date_str}%",)).fetchall()
    return rows


def fetch_period(days: int):
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).strftime("%Y-%m-%d")
    with sqlite3.connect(DB) as conn:
        rows = conn.execute("""
            SELECT timestamp, node_type, status, proof_level, fact, cause,
                   COALESCE(severity, 'INFO')
            FROM evidence_reports
            WHERE timestamp >= ?
            ORDER BY id
        """, (since,)).fetchall()
    return rows


def aggregate(rows):
    fails = [r for r in rows if r[2] == "FAIL"]
    degraded = [r for r in rows if r[2] == "DEGRADED"]
    passes = [r for r in rows if r[2] == "PASS"]

    causes = Counter()
    for r in rows:
        if r[2] in ("FAIL", "DEGRADED"):
            causes[classify_cause(r[5])] += 1

    guards = Counter(r[1] for r in rows)

    severity = Counter()
    for r in rows:
        if len(r) > 6:
            severity[r[6]] += 1

    return {
        "total": len(rows),
        "passes": len(passes),
        "fails": len(fails),
        "degraded": len(degraded),
        "severity": dict(severity),
        "top_causes": [c for c, _ in causes.most_common(5)],
        "most_noisy_guard": guards.most_common(1)[0][0] if guards else None,
    }


def write_daily_memory(date_str: str, stats: dict):
    path = MEMORY_DIR / f"{date_str}.json"
    payload = {"date": date_str, **stats}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return path


def build_weekly_report(rows):
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
    until = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    fails = [r for r in rows if r[2] == "FAIL"]
    degraded = [r for r in rows if r[2] == "DEGRADED"]
    passes = [r for r in rows if r[2] == "PASS"]

    by_day = Counter()
    for r in rows:
        if r[2] in ("FAIL", "DEGRADED"):
            by_day[(r[0] or "")[:10]] += 1

    cause_hist = Counter()
    for r in rows:
        if r[2] in ("FAIL", "DEGRADED"):
            cause_hist[classify_cause(r[5])] += 1

    lines = []
    lines.append("=" * 52)
    lines.append(f"  📚 WEEKLY LEARNING REPORT")
    lines.append(f"  {since} → {until} (UTC)")
    lines.append("=" * 52)
    lines.append("")
    lines.append(f"Всего событий : {len(rows)}")
    lines.append(f"  ✅ PASS      : {len(passes)}")
    lines.append(f"  ⚠️  DEGRADED  : {len(degraded)}")
    lines.append(f"  ❌ FAIL      : {len(fails)}")
    lines.append("")

    sev_hist = Counter()
    for r in rows:
        if len(r) > 6:
            sev_hist[r[6]] += 1
    if sev_hist:
        lines.append("─── По severity ───")
        for level in ("CRITICAL", "WARNING", "INFO"):
            cnt = sev_hist.get(level, 0)
            lines.append(f"  {level:<9}: {cnt}")
        lines.append("")

    if by_day:
        lines.append("─── Инциденты по дням ───")
        for day in sorted(by_day.keys()):
            lines.append(f"  {day}: {by_day[day]}")
        lines.append("")

    if cause_hist:
        lines.append("─── Категории проблем ───")
        for cat, cnt in cause_hist.most_common(7):
            lines.append(f"  {cnt:3d}× {cat}")
        lines.append("")

    # Топ конкретных причин
    specific = Counter()
    for r in rows:
        c = (r[5] or "").strip()
        if c and r[2] in ("FAIL", "DEGRADED"):
            specific[c[:70]] += 1
    if specific:
        lines.append("─── Топ конкретных причин ───")
        for cause, cnt in specific.most_common(5):
            lines.append(f"  ({cnt}×) {cause}")
        lines.append("")

    lines.append("=" * 52)
    return "\n".join(lines)


def send_telegram(text):
    token = get_secret("TELEGRAM_BOT_TOKEN")
    if not token:
        print("[!] Нет TELEGRAM_BOT_TOKEN")
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        r = requests.post(url, data={
            "chat_id": CHAT_ID,
            "text": text[:4000],
        }, timeout=30)
        return r.status_code == 200
    except Exception as e:
        print(f"[!] Telegram error: {e}")
        return False


def ensure_catalog_stub():
    """Заготовка каталога решений (этап 2)."""
    if CATALOG.exists():
        return
    stub = {
        "_note": "Каталог решений — этап 2. Здесь будут связки 'тип проблемы' → 'действие'.",
        "SCHEMA_MISSING": {"action": "apply_migration", "auto": False},
        "SERVICE_DOWN": {"action": "sv_up", "auto": False},
        "TOKEN_NOT_FOUND": {"action": "search_env_locations", "auto": False},
        "DB_INTEGRITY": {"action": "notify_and_backup", "auto": False},
        "DISK_FULL": {"action": "rotate_logs", "auto": False},
    }
    with open(CATALOG, "w", encoding="utf-8") as f:
        json.dump(stub, f, ensure_ascii=False, indent=2)


def main():
    force_weekly = "--weekly" in sys.argv

    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    rows_today = fetch_day(today)

    if rows_today:
        stats = aggregate(rows_today)
        path = write_daily_memory(today, stats)
        print(f"[MEMORY] {path}")
        print(f"[MEMORY] PASS={stats['passes']} DEGRADED={stats['degraded']} FAIL={stats['fails']}")
        if stats["top_causes"]:
            print(f"[MEMORY] Топ причин: {', '.join(stats['top_causes'])}")
    else:
        print(f"[MEMORY] Нет событий за {today}")

    ensure_catalog_stub()

    is_monday = datetime.datetime.now(datetime.timezone.utc).weekday() == 0
    if is_monday or force_weekly:
        rows_week = fetch_period(7)
        report = build_weekly_report(rows_week)
        WEEKLY_FILE.write_text(report, encoding="utf-8")
        print(f"[WEEKLY] {WEEKLY_FILE}")

        sent = send_telegram(report)
        print(f"[WEEKLY] Telegram: {'✅ отправлено' if sent else '❌ ошибка'}")


if __name__ == "__main__":
    main()
