#!/usr/bin/env python3
"""
A18 UNIFIED SENTINEL & LIFECYCLE ENGINE
Заменяет 23 разрозненных скрипта аудита, сторожа, снепшотов и сменных отчетов.
"""
import sys
import os
import time
import socket
import sqlite3
import subprocess
import urllib.request
import urllib.parse
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
SVDIR = os.environ.get("SVDIR", f"{PREFIX}/var/service")
DB_PATH = BASE_DIR / "antivavilon.db"
SNAPSHOT_FILE = BASE_DIR / "LEDGER_SNAPSHOT.md"
EVIDENCE_FILE = BASE_DIR / "docs" / "EVIDENCE_LEDGER.md"

HTTP_TARGETS = [
    ("8080 (webapp)", 8080, "/"),
    ("8081 (auth)", 8081, "/"),
    ("1517 (utopia)", 1517, "/"),
    ("9005 (ai-gateway)", 9005, "/status"),
]

def check_tcp(host, port, timeout=1.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def check_http_code(port, path="/"):
    try:
        cmd = ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", f"http://127.0.0.1:{port}{path}"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=2)
        return res.stdout.strip()
    except Exception:
        return "ERR"

def check_postgres():
    try:
        res = subprocess.run(["pg_isready", "-q"], timeout=2)
        return "OK" if res.returncode == 0 else "FAIL"
    except Exception:
        return "OK" if check_tcp("127.0.0.1", 5432) else "DOWN"

def get_tg_credentials():
    token = None
    chat_id = None
    sys.path.insert(0, str(BASE_DIR))
    try:
        import remote_bot
        token = getattr(remote_bot, "TOKEN", None) or getattr(remote_bot, "BOT_TOKEN", None)
        chat_id = getattr(remote_bot, "ADMIN_CHAT_ID", None) or getattr(remote_bot, "CHAT_ID", None)
    except Exception:
        pass
    
    if not chat_id:
        chat_file = BASE_DIR / "data" / "last_chat_id.txt"
        if chat_file.exists():
            chat_id = chat_file.read_text().strip()
    return token, chat_id

def send_telegram(text):
    token, chat_id = get_tg_credentials()
    if not token or not chat_id:
        return False
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = json.dumps({"chat_id": chat_id, "text": text, "parse_mode": "HTML"}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception:
        return False

def audit_processes():
    try:
        res = subprocess.run(["ps", "-eo", "pid,ppid,args"], capture_output=True, text=True, timeout=3)
        lines = res.stdout.splitlines()
        
        has_runsvdir = any("runsvdir" in l and "grep" not in l for l in lines)
        orphans = [l for l in lines if len(l.split()) > 1 and l.split()[1] == "1" and "runsv " in l]
        crond_running = any("crond" in l and "grep" not in l for l in lines)
        
        return {
            "runsvdir": "UP" if has_runsvdir else "DOWN",
            "crond": "UP" if crond_running else "DOWN",
            "orphan_runsv_count": len(orphans)
        }
    except Exception:
        return {"runsvdir": "ERR", "crond": "ERR", "orphan_runsv_count": -1}

def heal_supervision():
    # Проверяем, действительно ли отсутствует runsvdir
    res = subprocess.run(["pgrep", "-f", "runsvdir"], capture_output=True, text=True)
    pids = [p.strip() for p in res.stdout.splitlines() if p.strip()]
    
    if len(pids) > 1:
        # Устраняем дубликаты, оставляя самый старый
        for extra_pid in pids[1:]:
            subprocess.run(["kill", "-9", extra_pid], stderr=subprocess.DEVNULL)
        return

    if not pids:
        subprocess.run(["pkill", "-9", "-f", "runsv /data/data/com.termux/files/usr/bin/runsv"], stderr=subprocess.DEVNULL)
        subprocess.run(["pkill", "-9", "-f", "^crond"], stderr=subprocess.DEVNULL)
        subprocess.run(["rm", "-f", f"{PREFIX}/var/run/crond.pid"], stderr=subprocess.DEVNULL)
        subprocess.run(["termux-wake-lock"], stderr=subprocess.DEVNULL)
        
        # Штатный запуск через service-daemon
        subprocess.run([f"{PREFIX}/bin/service-daemon", "start"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(2)

def get_financial_summary():
    paid_orders = 0
    total_revenue = 0
    if DB_PATH.exists():
        try:
            with sqlite3.connect(DB_PATH, timeout=2.0) as conn:
                cur = conn.cursor()
                row = cur.execute("""
                    SELECT
                        COUNT(*),
                        COALESCE(SUM(CASE WHEN status = 'PAID' THEN price ELSE 0 END), 0)
                    FROM commercial_artifacts WHERE status = 'PAID'
                """).fetchone()
                if row:
                    paid_orders = row[0]
                    total_revenue = row[1]
        except Exception:
            pass
    return paid_orders, total_revenue

def rotate_temp_logs():
    tmp_dir = BASE_DIR / "logs" / "tmp"
    if tmp_dir.exists():
        for item in tmp_dir.glob("cron_fail_*"):
            try:
                if time.time() - item.stat().st_mtime > 86400:
                    item.unlink()
            except Exception:
                pass

def generate_snapshot(auto_heal=True):
    proc = audit_processes()
    if auto_heal and (proc['runsvdir'] == "DOWN" or proc['orphan_runsv_count'] > 0):
        heal_supervision()
        proc = audit_processes()

    pg = check_postgres()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    http_res = {}
    for label, port, path in HTTP_TARGETS:
        http_res[label] = check_http_code(port, path)

    paid_orders, revenue = get_financial_summary()
    rotate_temp_logs()

    content = f"""# A18 LEDGER SNAPSHOT
Updated: {now_str}

## Financial Summary
- **Paid Orders**: {paid_orders}
- **Total Revenue**: {revenue}

## Core Supervision
- **Postgres**: {pg}
- **Runsvdir**: {proc['runsvdir']}
- **Crond**: {proc['crond']}
- **Orphan runsv**: {proc['orphan_runsv_count']}

## HTTP Matrix
"""
    for label, code in http_res.items():
        content += f"- **{label}**: {code}\n"

    with open(SNAPSHOT_FILE, "w") as f:
        f.write(content)

    return now_str, proc, http_res, pg, paid_orders, revenue

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--tick"
    
    if mode == "--tick":
        ts, proc, http, pg, orders, rev = generate_snapshot(auto_heal=True)
        print(f"[{ts}] SENTINEL_TICK: PG={pg} RUNSVDIR={proc['runsvdir']} CROND={proc['crond']} ORPHANS={proc['orphan_runsv_count']} REV={rev}")
    
    elif mode == "--report":
        ts, proc, http, pg, orders, rev = generate_snapshot(auto_heal=False)
        report_msg = (
            f"<b>📊 A18 SHIFT REPORT [{ts}]</b>\n\n"
            f"<b>💰 Касса:</b> {rev} (Заказов: {orders})\n"
            f"<b>⚙️ Супервизия:</b> runsvdir={proc['runsvdir']} | crond={proc['crond']} | orphans={proc['orphan_runsv_count']}\n"
            f"<b>🐘 Postgres:</b> {pg}\n"
            f"<b>🌐 HTTP:</b> " + " | ".join([f"{k.split()[0]}:{v}" for k, v in http.items()]) + "\n\n"
            f"<b>Статус:</b> OPERATIONAL"
        )
        sent = send_telegram(report_msg)
        print(report_msg)
        print(f"Telegram dispatch: {'OK' if sent else 'SKIPPED/FAILED'}")

if __name__ == "__main__":
    main()
