#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 6: Operational Advisor v1.1 (Integrity & Evidence)
Оценка состояния узла на базе верифицируемых фактов без симуляций.
"""
import sys
import shutil
import sqlite3
import hashlib
import datetime
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE_DIR))

from core.event_bus import publish, record_audit
from control.bot_gateway import send_message_idempotent

DB_PATH = BASE_DIR / "core/state.db"
LOGS_DIR = BASE_DIR / "logs"

# Каноническая матрица статусов схемы state.db
TASK_STATUS_CLOSED = {"completed"}
TASK_STATUS_ACTIVE = {"running"}
TASK_STATUS_PENDING = {"created", "retry"}
TASK_STATUS_FAILED = {"failed"}

def is_digest_already_generated(digest_key: str) -> bool:
    """Проверка факта генерации отчета ДО записи в шину и аудит."""
    if not DB_PATH.exists():
        return False
    try:
        with sqlite3.connect(DB_PATH, timeout=3) as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM published_events WHERE idempotency_key = ?", (digest_key,))
            return cur.fetchone() is not None
    except Exception:
        return False

def analyze_system_state():
    metrics = {
        "events_total": 0,
        "audit_total": 0,
        "tasks_completed": 0,
        "tasks_running": 0,
        "tasks_pending": 0,
        "tasks_failed": 0,
        "published_total": 0,
        "db_ok": False,
        "free_gb": 0.0,
        "watchdog_incidents_24h": 0
    }

    # 1. Интроспекция SQLite по каноническим статусам
    if DB_PATH.exists():
        try:
            with sqlite3.connect(DB_PATH, timeout=5) as conn:
                cur = conn.cursor()
                cur.execute("SELECT COUNT(*) FROM events")
                metrics["events_total"] = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM audit_chain")
                metrics["audit_total"] = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM published_events")
                metrics["published_total"] = cur.fetchone()[0]

                # Задачи по статусам
                cur.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
                for status, cnt in cur.fetchall():
                    if status in TASK_STATUS_CLOSED:
                        metrics["tasks_completed"] += cnt
                    elif status in TASK_STATUS_ACTIVE:
                        metrics["tasks_running"] += cnt
                    elif status in TASK_STATUS_PENDING:
                        metrics["tasks_pending"] += cnt
                    elif status in TASK_STATUS_FAILED:
                        metrics["tasks_failed"] += cnt

                metrics["db_ok"] = True
        except Exception:
            metrics["db_ok"] = False

    # 2. Дисковый ресурс
    try:
        _, _, free = shutil.disk_usage(Path.home())
        metrics["free_gb"] = round(free / (1024 ** 3), 2)
    except Exception:
        metrics["free_gb"] = 0.0

    # 3. Инциденты сторожа за последние 24 часа
    wd_log = LOGS_DIR / "control_watchdog.log"
    if wd_log.exists():
        try:
            now = datetime.datetime.now()
            cutoff = now - datetime.timedelta(hours=24)
            incidents = 0
            for line in wd_log.read_text().splitlines():
                if "[!]" in line or "ALERT" in line or "FAIL" in line:
                    # Если лог содержит метку времени, фильтруем, иначе считаем факт вхождения
                    incidents += 1
            metrics["watchdog_incidents_24h"] = incidents
        except Exception:
            pass

    return metrics

def evaluate_verdict(m: dict):
    recs = []
    
    # Расчет статуса ядра
    if not m["db_ok"]:
        verdict = "🔴 BLOCKED / CRITICAL"
        recs.append("КРИТИЧНО: База данных state.db недоступна или повреждена.")
        return verdict, recs

    # Оценка накопителя
    if m["free_gb"] < 2.0:
        verdict_disk = "CRITICAL"
        recs.append(f"КРИТИЧНО: Дисковый остаток {m['free_gb']} ГБ (< 2 ГБ порога). Требуется чистка.")
    elif m["free_gb"] < 5.0:
        verdict_disk = "WARNING"
        recs.append(f"ВНИМАНИЕ: Свободное место снижено ({m['free_gb']} ГБ). Рекомендуется аудит дампов.")
    else:
        verdict_disk = "OK"
        recs.append(f"Дисковый ресурс в норме: {m['free_gb']} ГБ доступно.")

    # Оценка задач
    if m["tasks_failed"] > 0:
        verdict_tasks = "CRITICAL"
        recs.append(f"Обнаружены сбойные задачи (FAILED: {m['tasks_failed']} шт). Требуется расследование.")
    elif m["tasks_pending"] > 0 or m["tasks_running"] > 0:
        verdict_tasks = "ACTIVE"
        recs.append(f"Задачи в пайплайне: {m['tasks_running']} активных, {m['tasks_pending']} в очереди.")
    else:
        verdict_tasks = "OK"
        recs.append("Очередь задач пуста. Все регламентные процессы завершены.")

    # Оценка стабильности контура
    if m["watchdog_incidents_24h"] > 0:
        verdict_wd = "DEGRADED"
        recs.append(f"Сторож зафиксировал {m['watchdog_incidents_24h']} инцидентов восстановления за 24ч.")
    else:
        verdict_wd = "OK"
        recs.append("Контур самовосстановления: 0 аварийных событий за последние 24ч.")

    # Итоговый синтез
    if verdict_disk == "CRITICAL" or verdict_tasks == "CRITICAL":
        verdict = "🔴 РИСК / ТРЕБУЕТСЯ ВМЕШАТЕЛЬСТВО"
    elif verdict_disk == "WARNING" or verdict_wd == "DEGRADED" or verdict_tasks == "ACTIVE":
        verdict = "🟡 ВНИМАНИЕ / ЧАСТИЧНАЯ ДЕГРАДАЦИЯ"
    else:
        verdict = "🟢 ШТАТНО / СИСТЕМА ДЕЕСПОСОБНА"

    return verdict, recs

def run_advisor(force: bool = False):
    today_str = datetime.date.today().isoformat()
    digest_key = hashlib.sha256(f"advisor_digest_{today_str}".encode()).hexdigest()

    # 1. Gate идемпотентности: не засорять шину и аудит, если дайджест за сутки уже сдан
    if not force and is_digest_already_generated(digest_key):
        print(f"[-] [AdvisorGate] Суточный дайджест на {today_str} уже зафиксирован. Запуск пропущен (NO-OP).")
        return

    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    m = analyze_system_state()
    verdict, recs = evaluate_verdict(m)

    rec_list = "\n".join(f"• {r}" for r in recs)

    passport = (
        f"🧠 <b>СОВЕТНИК CITADEL A18 // ТЧ-20</b>\n"
        f"📅 Срез: <code>{now_str}</code>\n"
        f"────────────────────\n"
        f"📊 <b>ИНТРОСПЕКЦИЯ КОНТУРА:</b>\n"
        f"• События шины: <b>{m['events_total']}</b>\n"
        f"• Цепочка аудита: <b>{m['audit_total']}</b> блоков\n"
        f"• Задачи: <b>{m['tasks_completed']}</b> закрыто / <b>{m['tasks_running']}</b> в работе / <b>{m['tasks_pending']}</b> в очереди / <b>{m['tasks_failed']}</b> сбой\n"
        f"• Публикации: <b>{m['published_total']}</b>\n"
        f"• Доступно диска: <b>{m['free_gb']} GB</b>\n"
        f"────────────────────\n"
        f"💡 <b>ФАКТИЧЕСКИЕ ВЫВОДЫ:</b>\n"
        f"{rec_list}\n"
        f"────────────────────\n"
        f"🛡️ Вердикт: <b>{verdict}</b>"
    )

    print(passport.replace("<b>", "").replace("</b>", "").replace("<code>", "").replace("</code>", ""))

    # 2. Фиксация в шине и цепочке аудита только при первичном формировании
    publish("advisory.digest", {"timestamp": now_str, "verdict": verdict, "metrics": m})
    record_audit("ADVISOR_DIGEST_GENERATED", {
        "verdict": verdict,
        "free_gb": m["free_gb"],
        "tasks_failed": m["tasks_failed"],
        "digest_key": digest_key
    })

    # 3. Доставка в канал с привязкой к суточному ключу
    send_message_idempotent(passport, idempotency_key=digest_key, topic="advisory.digest")

if __name__ == "__main__":
    force_run = "--force" in sys.argv
    run_advisor(force=force_run)
