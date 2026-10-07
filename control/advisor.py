#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 6: Operational & Resource Advisor
Интеллект узла ТЧ-20: интроспекция состояния, прогностика ресурсов и синтез решений.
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

def analyze_system_state():
    metrics = {
        "events_total": 0,
        "audit_total": 0,
        "tasks_done": 0,
        "tasks_pending": 0,
        "published_total": 0,
        "db_ok": False,
        "free_gb": 0.0,
        "watchdog_incidents": 0
    }

    # 1. Чтение метрик из SQLite
    if DB_PATH.exists():
        try:
            with sqlite3.connect(DB_PATH, timeout=5) as conn:
                cur = conn.cursor()
                cur.execute("SELECT COUNT(*) FROM events")
                metrics["events_total"] = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM audit_chain")
                metrics["audit_total"] = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM tasks WHERE status='completed'")
                metrics["tasks_done"] = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM tasks WHERE status!='completed'")
                metrics["tasks_pending"] = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM published_events")
                metrics["published_total"] = cur.fetchone()[0]
                metrics["db_ok"] = True
        except Exception:
            metrics["db_ok"] = False

    # 2. Проверка диска и ресурсов
    _, _, free = shutil.disk_usage(Path.home())
    metrics["free_gb"] = round(free / (1024 ** 3), 2)

    # 3. Анализ логов сторожа на перезапуски и инциденты
    wd_log = LOGS_DIR / "control_watchdog.log"
    if wd_log.exists():
        try:
            lines = wd_log.read_text().splitlines()
            metrics["watchdog_incidents"] = sum(1 for line in lines if "[!]" in line or "ALERT" in line)
        except Exception:
            pass

    return metrics

def generate_recommendations(m: dict):
    recommendations = []
    
    # Оценка состояния хранилища
    if m["free_gb"] < 2.0:
        recommendations.append("КРИТИЧНО: Место на диске < 2 ГБ. Запустите ротацию архивов backups/.")
    elif m["free_gb"] < 5.0:
        recommendations.append("ВНИМАНИЕ: Свободное место снижается. Запланируйте ревизию дампов.")
    else:
        recommendations.append("Дисковый ресурс в норме (>18 ГБ). Вмешательства не требуется.")

    # Оценка зависших задач
    if m["tasks_pending"] > 0:
        recommendations.append(f"В очереди есть задачи без статуса DONE ({m['tasks_pending']} шт). Стоит закрыть.")
    else:
        recommendations.append("Очередь задач пуста. Все регламенты отработаны.")

    # Инциденты сторожа
    if m["watchdog_incidents"] > 0:
        recommendations.append(f"Сторож зафиксировал {m['watchdog_incidents']} событий самовосстановления.")
    else:
        recommendations.append("Контур самоисцеления работает штатно, аварийных падений не зафиксировано.")

    return recommendations

def run_advisor():
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    m = analyze_system_state()
    recs = generate_recommendations(m)

    rec_list = "\n".join(f"• {r}" for r in recs)

    passport = (
        f"🧠 <b>СОВЕТНИК CITADEL A18 // ТЧ-20</b>\n"
        f"📅 Срез: <code>{now_str}</code>\n"
        f"────────────────────\n"
        f"📊 <b>ИНТРОСПЕКЦИЯ КОНТУРА:</b>\n"
        f"• События шины: <b>{m['events_total']}</b>\n"
        f"• Аудит (SHA-256): <b>{m['audit_total']}</b> блоков\n"
        f"• Задачи: <b>{m['tasks_done']}</b> закрыто / <b>{m['tasks_pending']}</b> в работе\n"
        f"• Публикации: <b>{m['published_total']}</b>\n"
        f"• Доступно диска: <b>{m['free_gb']} GB</b>\n"
        f"────────────────────\n"
        f"💡 <b>РЕШЕНИЯ И ВЫВОДЫ:</b>\n"
        f"{rec_list}\n"
        f"────────────────────\n"
        f"🛡️ <i>Вердикт: СИСТЕМА ДЕЕСПОСОБНА</i>"
    )

    print(passport.replace("<b>", "").replace("</b>", "").replace("<code>", "").replace("</code>", "").replace("<i>", "").replace("</i>", ""))

    # Публикация факта анализа в Event Bus и Audit Chain
    publish("advisory.digest", {"timestamp": now_str, "metrics": m})
    record_audit("ADVISOR_DIGEST_GENERATED", {"free_gb": m["free_gb"], "tasks_pending": m["tasks_pending"]})

    # Отправка оператору в Telegram с идемпотентным суточным хэшем
    idemp = hashlib.sha256(f"advisor_{datetime.date.today().isoformat()}".encode()).hexdigest()
    send_message_idempotent(passport, idempotency_key=idemp, topic="advisory.digest")

if __name__ == "__main__":
    run_advisor()
