#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 6: Operational Advisor v1.1.1 (Time-Bounded Evidence)
Оценка состояния узла на базе доказанных фактов и временных границ логов.
"""
import sys
import shutil
import sqlite3
import hashlib
import datetime
import re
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

def analyze_watchdog_evidence():
    """
    Доказательная проверка сторожа:
    - Проверка физического наличия лога
    - Проверка актуальности (freshness): сторож ходит раз в 10 минут
    - Парсинг инцидентов строго за 24h окно
    """
    wd_log = LOGS_DIR / "control_watchdog.log"
    if not wd_log.exists():
        return {"status": "UNKNOWN", "incidents_24h": 0, "last_beat_min": None}

    now = datetime.datetime.now()
    try:
        mtime = datetime.datetime.fromtimestamp(wd_log.stat().st_mtime)
        last_beat_min = int((now - mtime).total_seconds() / 60)
    except Exception:
        return {"status": "UNKNOWN", "incidents_24h": 0, "last_beat_min": None}

    # Если лог не обновлялся > 30 минут при шаге cron 10 минут — сторож остановлен
    if last_beat_min > 30:
        return {"status": "STALE", "incidents_24h": 0, "last_beat_min": last_beat_min}

    incidents = 0
    cutoff = now - datetime.timedelta(hours=24)
    # Поиск инцидентов с верификацией временных меток
    try:
        for line in wd_log.read_text().splitlines():
            if any(k in line for k in ("[ERR]", "[!]", "ALERT", "FAIL", "CRITICAL")):
                # Попытка извлечь дату [YYYY-MM-DD HH:MM:SS] или схожие
                match = re.search(r"\[(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})\]", line)
                if match:
                    try:
                        ts = datetime.datetime.fromisoformat(match.group(1).replace(" ", "T"))
                        if ts >= cutoff:
                            incidents += 1
                    except Exception:
                        incidents += 1
                else:
                    incidents += 1
    except Exception:
        pass

    status = "INCIDENT" if incidents > 0 else "OK"
    return {"status": status, "incidents_24h": incidents, "last_beat_min": last_beat_min}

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
        "watchdog": analyze_watchdog_evidence()
    }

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

    try:
        _, _, free = shutil.disk_usage(Path.home())
        metrics["free_gb"] = round(free / (1024 ** 3), 2)
    except Exception:
        metrics["free_gb"] = 0.0

    return metrics

def evaluate_verdict(m: dict):
    recs = []

    if not m["db_ok"]:
        return "🔴 BLOCKED / DATABASE_UNAVAILABLE", ["КРИТИЧНО: База данных state.db недоступна."]

    # Диск
    if m["free_gb"] < 2.0:
        v_disk = "CRITICAL"
        recs.append(f"КРИТИЧНО: Свободное место {m['free_gb']} ГБ (< 2 ГБ). Требуется чистка.")
    elif m["free_gb"] < 5.0:
        v_disk = "WARNING"
        recs.append(f"ВНИМАНИЕ: Свободное место снижено ({m['free_gb']} ГБ).")
    else:
        v_disk = "OK"
        recs.append(f"Дисковый ресурс в норме: {m['free_gb']} ГБ доступно.")

    # Задачи
    if m["tasks_failed"] > 0:
        v_tasks = "CRITICAL"
        recs.append(f"Обнаружены сбойные задачи (FAILED: {m['tasks_failed']} шт).")
    elif m["tasks_pending"] > 0 or m["tasks_running"] > 0:
        v_tasks = "ACTIVE"
        recs.append(f"Задачи в пайплайне: {m['tasks_running']} активных, {m['tasks_pending']} в очереди.")
    else:
        v_tasks = "OK"
        recs.append("Очередь задач пуста. Регламенты завершены.")

    # Доказательный статус сторожа
    wd = m["watchdog"]
    if wd["status"] == "UNKNOWN":
        v_wd = "WARNING"
        recs.append("ВНИМАНИЕ: Журнал сторожа не найден. Доказательство здоровья отсутствует (UNKNOWN).")
    elif wd["status"] == "STALE":
        v_wd = "CRITICAL"
        recs.append(f"КРИТИЧНО: Сторож не обновлялся {wd['last_beat_min']} мин. Возможна остановка crond.")
    elif wd["status"] == "INCIDENT":
        v_wd = "DEGRADED"
        recs.append(f"Зафиксировано инцидентов восстановления: {wd['incidents_24h']} за 24ч.")
    else:
        v_wd = "OK"
        recs.append(f"Сторож активен (последний отклик: {wd['last_beat_min']} мин назад, 0 инцидентов).")

    # Синтез
    if v_disk == "CRITICAL" or v_tasks == "CRITICAL" or v_wd == "CRITICAL":
        verdict = "🔴 РИСК / ТРЕБУЕТСЯ ВМЕШАТЕЛЬСТВО"
    elif v_disk == "WARNING" or v_tasks == "ACTIVE" or v_wd in ("DEGRADED", "WARNING"):
        verdict = "🟡 ВНИМАНИЕ / ЧАСТИЧНАЯ ДЕГРАДАЦИЯ"
    else:
        verdict = "🟢 ШТАТНО / СИСТЕМА ДЕЕСПОСОБНА"

    return verdict, recs

def run_advisor(force: bool = False):
    today_str = datetime.date.today().isoformat()
    digest_key = hashlib.sha256(f"advisor_digest_{today_str}".encode()).hexdigest()

    if not force and is_digest_already_generated(digest_key):
        print(f"[-] [AdvisorGate] Суточный дайджест на {today_str} уже зафиксирован. Запуск пропущен (NO-OP).")
        return

    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    m = analyze_system_state()
    verdict, recs = evaluate_verdict(m)

    rec_list = "\n".join(f"• {r}" for r in recs)
    wd = m["watchdog"]
    wd_str = f"{wd['status']} ({wd['last_beat_min']}m ago)" if wd['last_beat_min'] is not None else wd['status']

    passport = (
        f"🧠 <b>СОВЕТНИК CITADEL A18 // ТЧ-20</b>\n"
        f"📅 Срез: <code>{now_str}</code>\n"
        f"────────────────────\n"
        f"📊 <b>ИНТРОСПЕКЦИЯ КОНТУРА:</b>\n"
        f"• События шины: <b>{m['events_total']}</b>\n"
        f"• Цепочка аудита: <b>{m['audit_total']}</b> блоков\n"
        f"• Задачи: <b>{m['tasks_completed']}</b> закрыто / <b>{m['tasks_running']}</b> в работе / <b>{m['tasks_pending']}</b> в очереди\n"
        f"• Доступно диска: <b>{m['free_gb']} GB</b>\n"
        f"• Статус сторожа: <b>{wd_str}</b>\n"
        f"────────────────────\n"
        f"💡 <b>ФАКТИЧЕСКИЕ ВЫВОДЫ:</b>\n"
        f"{rec_list}\n"
        f"────────────────────\n"
        f"🛡️ Вердикт: <b>{verdict}</b>"
    )

    print(passport.replace("<b>", "").replace("</b>", "").replace("<code>", "").replace("</code>", ""))

    publish("advisory.digest", {"timestamp": now_str, "verdict": verdict, "metrics": m})
    record_audit("ADVISOR_DIGEST_GENERATED", {
        "verdict": verdict,
        "free_gb": m["free_gb"],
        "watchdog_status": wd["status"],
        "digest_key": digest_key
    })

    send_message_idempotent(passport, idempotency_key=digest_key, topic="advisory.digest")

if __name__ == "__main__":
    force_run = "--force" in sys.argv
    run_advisor(force=force_run)
