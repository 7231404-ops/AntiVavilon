#!/usr/bin/env python3
"""Ежедневный отчёт по лидам → Telegram (через Outbox)."""
import os
import sys
import time
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta, date

BASE = Path.home() / "AntiVavilon"
DB_FILE = BASE / "a18_leads.db"
sys.path.insert(0, str(BASE / "scripts"))

from tg_queue import push_message, flush_queue


def get_stats(target_date):
    """Статистика лидов за конкретный день (по локальному времени)."""
    if not DB_FILE.exists():
        return {"total": 0, "amount": 0, "by_source": {}, "by_tariff": {}, "leads": []}

    # Переводим локальный день в UTC-диапазон (SQLite CURRENT_TIMESTAMP = UTC)
    local_start = datetime.combine(target_date, datetime.min.time())
    local_end = local_start + timedelta(days=1)
    offset = timedelta(seconds=-time.timezone)  # +5ч для UTC+5
    utc_start = (local_start - offset).strftime("%Y-%m-%d %H:%M:%S")
    utc_end = (local_end - offset).strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT id, name, tariff, amount, source, created_at
        FROM leads
        WHERE created_at >= ? AND created_at < ?
        ORDER BY id DESC
    """, (utc_start, utc_end)).fetchall()
    conn.close()

    total = len(rows)
    amount = sum(r["amount"] or 0 for r in rows)
    by_source, by_tariff = {}, {}
    for r in rows:
        src = r["source"] or "—"
        by_source[src] = by_source.get(src, 0) + 1
        trf = r["tariff"] or "—"
        by_tariff[trf] = by_tariff.get(trf, 0) + 1

    return {
        "total": total,
        "amount": amount,
        "by_source": by_source,
        "by_tariff": by_tariff,
        "leads": [dict(r) for r in rows],
    }


def get_week_stats():
    """Статистика за последние 7 дней."""
    if not DB_FILE.exists():
        return {"total": 0, "amount": 0}
    cutoff = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_FILE, timeout=10)
    row = conn.execute("""
        SELECT COUNT(*) as total, COALESCE(SUM(amount), 0) as amount
        FROM leads WHERE date(created_at) >= ?
    """, (cutoff,)).fetchone()
    conn.close()
    return {"total": row[0], "amount": row[1]}


def fmt_money(n):
    return f"{n:,}".replace(",", " ")


def build_report():
    today = get_stats(date.today())
    yesterday = get_stats(date.today() - timedelta(days=1))
    week = get_week_stats()

    L = []
    L.append(f"📊 <b>Отчёт по лидам — {datetime.now().strftime('%d.%m.%Y')}</b>")
    L.append("")

    # Сегодня
    L.append("<b>Сегодня:</b>")
    if today["total"] == 0:
        L.append("  😴 Лидов нет")
    else:
        avg = today["amount"] // today["total"]
        L.append(f"  💰 Выручка: <b>{fmt_money(today['amount'])} ₸</b>")
        L.append(f"  📈 Лидов: <b>{today['total']}</b>")
        L.append(f"  💵 Средний чек: {fmt_money(avg)} ₸")
        L.append("")
        L.append("<b>Источники:</b>")
        for src, cnt in sorted(today["by_source"].items(), key=lambda x: -x[1]):
            L.append(f"  • {src}: {cnt}")
        if len(today["by_tariff"]) > 1:
            L.append("")
            L.append("<b>Услуги:</b>")
            for trf, cnt in sorted(today["by_tariff"].items(), key=lambda x: -x[1])[:5]:
                name = trf[:40] if len(trf) > 40 else trf
                L.append(f"  • {name}: {cnt}")
        L.append("")
        L.append("<b>Последние:</b>")
        for lead in today["leads"][:3]:
            name = (lead["name"] or "—")[:25]
            L.append(f"  • #{lead['id']} {name} — {fmt_money(lead['amount'] or 0)} ₸")

    L.append("")

    # Динамика
    if yesterday["total"] > 0 or today["total"] > 0:
        delta = today["total"] - yesterday["total"]
        arrow = "📈" if delta > 0 else "📉" if delta < 0 else "➡️"
        L.append(f"<b>Вчера:</b> {yesterday['total']} лидов, {fmt_money(yesterday['amount'])} ₸")
        L.append(f"<b>Динамика:</b> {arrow} {abs(delta):+d} лидов" if delta != 0 else f"<b>Динамика:</b> ➡️ без изменений")

    L.append("")

    # За неделю
    L.append("<b>За 7 дней:</b>")
    L.append(f"  📈 Лидов: {week['total']}")
    L.append(f"  💰 Выручка: {fmt_money(week['amount'])} ₸")
    if week["total"] > 0:
        L.append(f"  💵 Средний чек: {fmt_money(week['amount'] // week['total'])} ₸")

    return "\n".join(L)


def main():
    report = build_report()
    print(report)
    print("---")
    try:
        push_message(report)
        sent = flush_queue()
        print(f"[{'✓' if sent > 0 else '•'}] Отчёт {'отправлен в TG' if sent > 0 else 'в очереди (уйдёт через cron)'}")
    except Exception as e:
        print(f"[!] Ошибка: {e}")


if __name__ == "__main__":
    main()
