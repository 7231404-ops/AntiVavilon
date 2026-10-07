#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 6: Operational Advisor v1.1.3 (Recovery & Escalation Gate)
Интеллект узла ТЧ-20: интроспекция, динамический вердикт, аварийный пробой и авто-квитирование.
"""
import sys
import os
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
STATUS_DIR = BASE_DIR / "status"
STATUS_DIR.mkdir(parents=True, exist_ok=True)
ESCALATION_FLAG = STATUS_DIR / "ESCALATION.active"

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
            cur.execute("SELECT 1 FROM published_events WHERE event_hash = ?", (digest_key,))
            return cur.fetchone() is not None
    except Exception:
        return False

def analyze_watchdog_evidence():
    """Доказательная проверка сторожа по временным границам."""
    wd_log = LOGS_DIR / "control_watchdog.log"
    if not wd_log.exists():
        return {"status": "UNKNOWN", "incidents_24h": 0, "last_beat_min": None}

    now = datetime.datetime.now()
    try:
        mtime = datetime.datetime.fromtimestamp(wd_log.stat().st_mtime)
        last_beat_min = int((now - mtime).total_seconds() / 60)
    except Exception:
        return {"status": "UNKNOWN", "incidents_24h": 0, "last_beat_min": None}

    if last_beat_min > 30:
        return {"status": "STALE", "incidents_24h": 0, "last_beat_min": last_beat_min}

    incidents = 0
    cutoff = now - datetime.timedelta(hours=24)
    try:
        for line in wd_log.read_text().splitlines():
            if any(k in line for k in ("[ERR]", "[!]", "ALERT", "FAIL", "CRITICAL")):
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
        return "🔴 BLOCKED / DATABASE_UNAVAILABLE", ["КРИТИЧНО: База данных state.db недоступна."], True

    is_critical = False

    if m["free_gb"] < 2.0:
        v_disk = "CRITICAL"
        is_critical = True
        recs.append(f"КРИТИЧНО: Свободное место {m['free_gb']} ГБ (< 2 ГБ).")
    elif m["free_gb"] < 5.0:
        v_disk = "WARNING"
        recs.append(f"ВНИМАНИЕ: Свободное место снижено ({m['free_gb']} ГБ).")
    else:
        v_disk = "OK"
        recs.append(f"Дисковый ресурс в норме: {m['free_gb']} ГБ доступно.")

    if m["tasks_failed"] > 0:
        v_tasks = "CRITICAL"
        is_critical = True
        recs.append(f"КРИТИЧНО: Обнаружены сбойные задачи (FAILED: {m['tasks_failed']} шт).")
    elif m["tasks_pending"] > 0 or m["tasks_running"] > 0:
        v_tasks = "ACTIVE"
        recs.append(f"Задачи в пайплайне: {m['tasks_running']} активных, {m['tasks_pending']} в очереди.")
    else:
        v_tasks = "OK"
        recs.append("Очередь задач пуста. Все регламенты завершены.")

    wd = m["watchdog"]
    if wd["status"] == "UNKNOWN":
        v_wd = "WARNING"
        recs.append("ВНИМАНИЕ: Журнал сторожа не найден (UNKNOWN).")
    elif wd["status"] == "STALE":
        v_wd = "CRITICAL"
        is_critical = True
        recs.append(f"КРИТИЧНО: Сторож не обновлялся {wd['last_beat_min']} мин. Возможна остановка crond.")
    elif wd["status"] == "INCIDENT":
        v_wd = "DEGRADED"
        recs.append(f"Зафиксировано инцидентов восстановления: {wd['incidents_24h']} за 24ч.")
    else:
        v_wd = "OK"
        recs.append(f"Сторож активен (отклик: {wd['last_beat_min']} мин назад, 0 инцидентов).")

    if is_critical or v_disk == "CRITICAL" or v_tasks == "CRITICAL" or v_wd == "CRITICAL":
        verdict = "🔴 РИСК / ТРЕБУЕТСЯ ВМЕШАТЕЛЬСТВО"
        is_critical = True
    elif v_disk == "WARNING" or v_tasks == "ACTIVE" or v_wd in ("DEGRADED", "WARNING"):
        verdict = "🟡 ВНИМАНИЕ / ЧАСТИЧНАЯ ДЕГРАДАЦИЯ"
    else:
        verdict = "🟢 ШТАТНО / СИСТЕМА ДЕЕСПОСОБНА"

    return verdict, recs, is_critical

def run_advisor(force: bool = False):
    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M")
    today_str = datetime.date.today().isoformat()
    daily_digest_key = hashlib.sha256(f"advisor_digest_{today_str}".encode()).hexdigest()

    m = analyze_system_state()
    verdict, recs, is_critical = evaluate_verdict(m)

    # Проверка предшествующей активной аварии
    was_in_escalation = ESCALATION_FLAG.exists()

    if is_critical:
        # Взводим флаг для репитера
        try:
            ESCALATION_FLAG.write_text(f"{now_str}\n{verdict}\n")
        except Exception:
            pass
        hour_tag = now.strftime("%Y-%m-%d_%H")
        digest_key = hashlib.sha256(f"advisor_escalation_{hour_tag}".encode()).hexdigest()
        prefix = "🚨 <b>[CRITICAL_ESCALATION]</b>\n"
        topic = "incident.escalated"
    elif was_in_escalation and not is_critical:
        # СНЯТИЕ АВАРИИ (RECOVERY GATE)
        try:
            ESCALATION_FLAG.unlink(missing_ok=True)
        except Exception:
            pass
        sec_tag = now.strftime("%Y-%m-%d_%H%M%S")
        digest_key = hashlib.sha256(f"advisor_recovery_{sec_tag}".encode()).hexdigest()
        prefix = "✅ <b>[INCIDENT_RESOLVED // КОНТУР ВОССТАНОВЛЕН]</b>\n"
        topic = "incident.resolved"
        # Восстановление пробивает суточный затвор принудительно
        force = True
    else:
        digest_key = daily_digest_key
        prefix = ""
        topic = "advisory.digest"

    # Затвор идемпотентности
    if not force and is_digest_already_generated(digest_key):
        if not is_critical:
            print(f"[-] [AdvisorGate] Суточный дайджест на {today_str} уже зафиксирован. Запуск пропущен (NO-OP).")
            return
        else:
            print(f"[-] [AdvisorGate] Эскалация на час {now.hour}:00 уже отправлена. Повторный спам подавлен.")
            return

    rec_list = "\n".join(f"• {r}" for r in recs)
    wd = m["watchdog"]
    wd_str = f"{wd['status']} ({wd['last_beat_min']}m ago)" if wd['last_beat_min'] is not None else wd['status']

    passport = (
        f"{prefix}🧠 <b>СОВЕТНИК CITADEL A18 // ТЧ-20</b>\n"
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

    publish(topic, {"timestamp": now_str, "verdict": verdict, "metrics": m})
    audit_action = "ADVISOR_ESCALATION_TRIGGERED" if is_critical else ("ADVISOR_INCIDENT_RESOLVED" if topic == "incident.resolved" else "ADVISOR_DIGEST_GENERATED")
    record_audit(audit_action, {
        "verdict": verdict,
        "free_gb": m["free_gb"],
        "watchdog_status": wd["status"],
        "digest_key": digest_key,
        "is_critical": is_critical
    })

    send_message_idempotent(passport, idempotency_key=digest_key, topic=topic)

if __name__ == "__main__":
    force_run = "--force" in sys.argv
    run_advisor(force=force_run)
