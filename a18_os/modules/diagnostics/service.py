from a18_os.core import connect
import os, sqlite3

def get_status():
    try:
        with connect() as conn:
            enterprises = conn.execute("SELECT COUNT(*) FROM enterprises").fetchone()[0]
            pipeline = conn.execute("SELECT COUNT(*) FROM pipeline WHERE stage != 'completed'").fetchone()[0]
            projects = conn.execute("SELECT COUNT(*) FROM project_portfolio").fetchone()[0]
            return {
                "enterprises": enterprises,
                "pipeline": pipeline,
                "projects": projects,
                "db_ok": True
            }
    except Exception as e:
        return {"error": str(e), "db_ok": False}

def get_diagnostics():
    status = get_status()
    if not status["db_ok"]:
        return f"🔴 Ошибка доступа к БД: {status.get('error', 'неизвестна')}"
    lines = [
        "🔍 ГЛУБОКАЯ ДИАГНОСТИКА",
        "=" * 40,
        f"✅ База данных: {status['db_ok']}",
        f"🏢 Предприятий: {status['enterprises']}",
        f"📈 Активных сделок: {status['pipeline']}",
        f"🗂 Проектов в портфеле: {status['projects']}",
    ]
    # Дополнительно: последние события из event_log (если есть)
    try:
        with connect() as conn:
            events = conn.execute("SELECT level, event_type, details, timestamp FROM event_log ORDER BY rowid DESC LIMIT 5").fetchall()
        if events:
            lines.append("\n📋 Последние события:")
            for lvl, typ, details, ts in events:
                icon = "💼" if lvl == 'BUSINESS' else ("⚠️" if lvl == 'MANAGEMENT' else "⚙️")
                lines.append(f"  {icon} [{ts}] {typ}: {details}")
    except:
        pass
    return "\n".join(lines)
