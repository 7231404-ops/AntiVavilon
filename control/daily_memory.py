#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 7: Digital Memory & Audit Analysis
Фиксация хроники суток и мониторинг жизненного цикла узла.
"""
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "core/state.db"
MEMORY_DIR = BASE_DIR / "knowledge/memory"
MEMORY_DIR.mkdir(parents=True, exist_ok=True)

def record_daily_chronicle():
    today = datetime.now().strftime("%Y-%m-%d")
    out_file = MEMORY_DIR / f"chronicle_{today}.md"

    if not DB_PATH.exists():
        print("[!] state.db не обнаружена.")
        return

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        # Статистика событий
        cur.execute("SELECT COUNT(*) FROM events")
        total_events = cur.fetchone()[0]

        # Статистика задач
        cur.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
        task_stats = {row[0]: row[1] for row in cur.fetchall()}

        # Статистика публикаций
        cur.execute("SELECT COUNT(*) FROM published_events")
        total_published = cur.fetchone()[0]

        # Журнал аудита
        cur.execute("SELECT seq, entry_type, timestamp, hash FROM audit_chain ORDER BY seq DESC LIMIT 15")
        audit_records = cur.fetchall()

    lines = [
        f"# Хроника Citadel A18 | {today}",
        f"- **Локация узла:** Костанай, ТЧ-20",
        f"- **Время генерации отчета:** {datetime.now().strftime('%H:%M:%S')}",
        "",
        "## Состояние контуров",
        f"- **Событий в Event Bus:** {total_events}",
        f"- **Уникальных публикаций (Anti-Duplicate):** {total_published}",
        f"- **Задачи:** Завершено: {task_stats.get('completed', 0)} | Ошибок: {task_stats.get('failed', 0)} | В работе: {task_stats.get('running', 0)}",
        "",
        "## Аудит ядра (SHA-256 Chain)"
    ]

    for r in audit_records:
        lines.append(f"- `#{r['seq']}` `[{r['timestamp']}]` **{r['entry_type']}** (SHA: `{r['hash'][:12]}...`)")

    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"[+] Цифровая память суток зафиксирована: knowledge/memory/chronicle_{today}.md")

if __name__ == "__main__":
    record_daily_chronicle()
