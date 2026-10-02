import os
import sys
import json
import sqlite3
import hashlib
import shutil
import argparse
import subprocess
from datetime import datetime, timezone
from pathlib import Path

WORKDIR = Path.home() / "AntiVavilon"
CONTRACT_PATH = WORKDIR / "contracts" / "a18_operating_contract_v1.json"
EVIDENCE_DB = WORKDIR / "antivavilon.db"
BACKUP_DIR = WORKDIR / "backups" / "evidence_db_snapshots"
ALERT_LOG = WORKDIR / "logs" / "alerts.log"

class EvidenceGateEngine:
    def __init__(self, mode: str = "hard"):
        self.mode = mode.lower()
        self.contract = self._load_contract()
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        ALERT_LOG.parent.mkdir(parents=True, exist_ok=True)
        self._init_evidence_schema()

    def _load_contract(self):
        if not CONTRACT_PATH.exists():
            return {"principles": []}
        with open(CONTRACT_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    def _init_evidence_schema(self):
        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS evidence_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    node_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    fact TEXT NOT NULL,
                    cause TEXT,
                    risk TEXT,
                    next_step TEXT,
                    expected_result TEXT,
                    checksum_sha256 TEXT,
                    raw_evidence TEXT,
                    contract_violations TEXT,
                    enforced_mode TEXT,
                    proof_level TEXT DEFAULT 'FACT',
                    severity TEXT NOT NULL DEFAULT 'INFO'
                );
            """)
            conn.commit()

    def _make_db_backup(self):
        if EVIDENCE_DB.exists():
            ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            b_path = BACKUP_DIR / f"antivavilon_{ts}.db.bak"
            shutil.copy2(EVIDENCE_DB, b_path)
            return str(b_path)
        return None

    def _record_alert(self, ts: str, node: str, stat: str, plevel: str, fact: str, violations: list):
        alert_entry = (
            f"[{ts}] ALERT // NODE: {node} | STATUS: {stat} | PROOF: {plevel}\n"
            f"  FACT: {fact}\n"
        )
        if violations:
            alert_entry += f"  VIOLATIONS: {', '.join(violations)}\n"
        alert_entry += "-" * 50 + "\n"
        
        with open(ALERT_LOG, "a", encoding="utf-8") as f:
            f.write(alert_entry)

    @staticmethod
    def classify_severity(status: str, cause: str) -> str:
        s = (status or "").upper()
        c = (cause or "").lower()
        if s == "PASS":
            return "INFO"
        if s == "DEGRADED":
            return "WARNING"
        if s == "FAIL":
            critical_markers = (
                "схем", "schema", "table", "таблиц",
                "column", "колонк", "integrity",
                "database", "база", "диск", "disk",
            )
            if any(k in c for k in critical_markers):
                return "CRITICAL"
            return "WARNING"
        return "INFO"

    def evaluate(self, node_type: str, status: str, fact: str, cause: str = "", 
                 risk: str = "", next_step: str = "", expected_result: str = "", 
                 raw_evidence: str = "", proof_level: str = "FACT") -> dict:
        
        node = node_type.upper()
        stat = status.upper()
        plevel = proof_level.upper()
        violations = []

        if node not in ["LOCAL", "REMOTE"]:
            violations.append("Rule 6: Недопустимый тип среды (только LOCAL или REMOTE)")

        if "401" in fact and "409" in fact:
            violations.append("Rule 7: Смешивание 401 (Unauthorized) и 409 (Conflict)")

        if stat == "PASS" and (not raw_evidence or raw_evidence.strip() in ["", "N/A", "none"]):
            violations.append("Rule 21: Статус PASS заблокирован — отсутствует сырой артефакт доказательства (raw_evidence)")

        original_status = stat
        if self.mode == "hard" and violations and stat == "PASS":
            stat = "FAIL"

        sha256_hash = hashlib.sha256(raw_evidence.encode("utf-8")).hexdigest() if raw_evidence else "N/A"
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        sev = self.classify_severity(stat, cause)

        if stat in ["FAIL", "DEGRADED"] or plevel == "UNKNOWN" or violations:
            self._record_alert(ts, node, stat, plevel, fact, violations)

        self._make_db_backup()

        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            conn.execute("""
                INSERT INTO evidence_reports 
                (timestamp, node_type, status, fact, cause, risk, next_step, expected_result, checksum_sha256, raw_evidence, contract_violations, enforced_mode, proof_level, severity)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (ts, node, stat, fact, cause, risk, next_step, expected_result, sha256_hash, raw_evidence, json.dumps(violations), self.mode, plevel, sev))
            conn.commit()

        report_text = (
            f"========================================================\n"
            f"          🛡️ A18 EVIDENCE GATE REPORT // {node}\n"
            f"========================================================\n"
            f"СТАТУС:            {stat}" + (f" (FORCED FROM {original_status})" if stat != original_status else "") + "\n"
            f"SEVERITY:          {sev}\n"
            f"УРОВЕНЬ ДОКАЗАННОСТИ: [{plevel}]\n"
            f"РЕЖИМ КОНТРОЛЯ:    {self.mode.upper()}\n"
            f"ВРЕМЯ ФИКСАЦИИ:    {ts}\n"
            f"CHECKSUM (SHA256): {sha256_hash[:16]}...\n\n"
            f"ФАКТ:\n{fact}\n\n"
            f"ПРИЧИНА:\n{cause or 'N/A'}\n\n"
            f"РИСК:\n{risk or 'N/A'}\n\n"
            f"СЛЕДУЮЩИЙ ШАГ:\n{next_step or 'N/A'}\n\n"
            f"ОЖИДАЕМЫЙ РЕЗУЛЬТАТ:\n{expected_result or 'N/A'}\n"
        )
        if violations:
            report_text += f"\n⚠️ НАРУШЕНИЯ КОНТРАКТА ({len(violations)}):\n" + "\n".join(f" • {v}" for v in violations) + "\n"
        
        report_text += "========================================================"
        return {"report_text": report_text, "violations": violations, "checksum": sha256_hash, "status": stat, "proof_level": plevel, "severity": sev}

    def get_stats(self):
        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            rows = conn.execute("""
                SELECT proof_level, status, COUNT(*) 
                FROM evidence_reports 
                GROUP BY proof_level, status 
                ORDER BY COUNT(*) DESC;
            """).fetchall()
            total = conn.execute("SELECT COUNT(*) FROM evidence_reports;").fetchone()[0]
            
            lines = [f"📊 **Аналитика уровней доказанности (Всего отчётов: {total}):**\n"]
            for plevel, stat, cnt in rows:
                lines.append(f"• `[{plevel or 'N/A'}]` Status: **{stat}** — {cnt} записей ({round((cnt/total)*100, 1)}%)")
            return "\n".join(lines)

    def get_daily_stats(self):
        today_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            rows = conn.execute("""
                SELECT proof_level, status, COUNT(*) 
                FROM evidence_reports 
                WHERE timestamp LIKE ?
                GROUP BY proof_level, status 
                ORDER BY COUNT(*) DESC;
            """, (f"{today_date}%",)).fetchall()
            
            total_today = conn.execute("SELECT COUNT(*) FROM evidence_reports WHERE timestamp LIKE ?;", (f"{today_date}%",)).fetchone()[0]
            
            if total_today == 0:
                return f"📅 За сегодня ({today_date}) отчётов пока нет."

            lines = [f"📅 **Суточная статистика за {today_date} UTC (Всего: {total_today}):**\n"]
            for plevel, stat, cnt in rows:
                pct = round((cnt / total_today) * 100, 1)
                lines.append(f"• `[{plevel or 'N/A'}]` Status: **{stat}** — {cnt} ({pct}%)")
            return "\n".join(lines)

    def get_weekly_stats(self):
        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            rows = conn.execute("""
                SELECT proof_level, status, COUNT(*) 
                FROM evidence_reports 
                WHERE timestamp >= datetime('now', '-7 days')
                GROUP BY proof_level, status 
                ORDER BY COUNT(*) DESC;
            """).fetchall()
            
            total_week = conn.execute("""
                SELECT COUNT(*) 
                FROM evidence_reports 
                WHERE timestamp >= datetime('now', '-7 days');
            """).fetchone()[0]
            
            if total_week == 0:
                return "🗓️ За последние 7 дней отчётов не зафиксировано."

            lines = [f"🗓️ **Статистика за последние 7 дней (Всего: {total_week}):**\n"]
            for plevel, stat, cnt in rows:
                pct = round((cnt / total_week) * 100, 1)
                lines.append(f"• `[{plevel or 'N/A'}]` Status: **{stat}** — {cnt} ({pct}%)")
            return "\n".join(lines)

    def get_weekly_comparison(self):
        return self._compare_windows(window_days=7, label="7 дней")

    def get_monthly_comparison(self):
        return self._compare_windows(window_days=30, label="30 дней")

    def _compare_windows(self, window_days: int, label: str):
        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            curr_rows = conn.execute(f"""
                SELECT proof_level, status, COUNT(*)
                FROM evidence_reports
                WHERE timestamp >= datetime('now', '-{window_days} days')
                GROUP BY proof_level, status;
            """).fetchall()
            total_curr = conn.execute(f"SELECT COUNT(*) FROM evidence_reports WHERE timestamp >= datetime('now', '-{window_days} days');").fetchone()[0]

            prev_rows = conn.execute(f"""
                SELECT proof_level, status, COUNT(*)
                FROM evidence_reports
                WHERE timestamp >= datetime('now', '-{window_days * 2} days') AND timestamp < datetime('now', '-{window_days} days')
                GROUP BY proof_level, status;
            """).fetchall()
            total_prev = conn.execute(f"SELECT COUNT(*) FROM evidence_reports WHERE timestamp >= datetime('now', '-{window_days * 2} days') AND timestamp < datetime('now', '-{window_days} days');").fetchone()[0]

            curr_map = {(r[0] or 'N/A', r[1]): r[2] for r in curr_rows}
            prev_map = {(r[0] or 'N/A', r[1]): r[2] for r in prev_rows}
            all_keys = sorted(set(curr_map.keys()) | set(prev_map.keys()))

            lines = [
                f"⚖️ **Динамика: Текущие {label} (Всего: {total_curr}) vs Предыдущие {label} (Всего: {total_prev}):**\n"
            ]

            if total_curr == 0 and total_prev == 0:
                return f"⚖️ Нет данных за последние {window_days * 2} дней."

            curr_failures = 0
            prev_failures = 0

            for plevel, stat in all_keys:
                c_cnt = curr_map.get((plevel, stat), 0)
                p_cnt = prev_map.get((plevel, stat), 0)
                diff = c_cnt - p_cnt
                diff_str = f"+{diff}" if diff > 0 else str(diff)
                
                c_pct = round((c_cnt / total_curr * 100), 1) if total_curr > 0 else 0.0
                p_pct = round((p_cnt / total_prev * 100), 1) if total_prev > 0 else 0.0
                pct_diff = round(c_pct - p_pct, 1)
                pct_diff_str = f"+{pct_diff}%" if pct_diff > 0 else f"{pct_diff}%"

                if stat in ["FAIL", "DEGRADED"] or plevel == "UNKNOWN":
                    curr_failures += c_cnt
                    prev_failures += p_cnt

                lines.append(f"• `[{plevel}]` **{stat}**: {p_cnt} ({p_pct}%) → {c_cnt} ({c_pct}%) | Δ: **{diff_str}** ({pct_diff_str})")

            curr_fail_pct = (curr_failures / total_curr * 100) if total_curr > 0 else 0.0
            prev_fail_pct = (prev_failures / total_prev * 100) if total_prev > 0 else 0.0
            anomaly_delta = round(curr_fail_pct - prev_fail_pct, 1)

            if anomaly_delta > 10.0:
                lines.append(f"\n⚠️ **TREND ALERT:** Доля сбоев выросла на +{anomaly_delta}% за анализируемый интервал!")
                ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                self._record_alert(ts, "LOCAL", "DEGRADED", "TREND", f"Рост сбоев на +{anomaly_delta}% ({label})", ["Comparative Degradation Alert"])

            return "\n".join(lines)

    def get_monthly_stats(self):
        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            rows = conn.execute("""
                SELECT proof_level, status, COUNT(*) 
                FROM evidence_reports 
                WHERE timestamp >= datetime('now', '-30 days')
                GROUP BY proof_level, status 
                ORDER BY COUNT(*) DESC;
            """).fetchall()
            
            total_month = conn.execute("""
                SELECT COUNT(*) 
                FROM evidence_reports 
                WHERE timestamp >= datetime('now', '-30 days');
            """).fetchone()[0]
            
            if total_month == 0:
                return "📈 За последние 30 дней отчётов не зафиксировано."

            fail_count = sum(cnt for plevel, stat, cnt in rows if stat in ["FAIL", "DEGRADED"] or plevel == "UNKNOWN")
            fail_pct = round((fail_count / total_month) * 100, 1)

            lines = [f"📈 **Статистика за 30 дней (Всего: {total_month}):**\n"]
            for plevel, stat, cnt in rows:
                pct = round((cnt / total_month) * 100, 1)
                lines.append(f"• `[{plevel or 'N/A'}]` Status: **{stat}** — {cnt} ({pct}%)")

            lines.append(f"\nСтабильность контура: **{round(100 - fail_pct, 1)}%** (Аномалий: {fail_pct}%)")

            if fail_pct > 10.0:
                lines.append("⚠️ **TREND ALERT:** Доля сбоев превышает порог 10%!")
                ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                self._record_alert(ts, "LOCAL", "DEGRADED", "TREND", f"30-дневная доля сбоев {fail_pct}% превысила 10%", ["Trend Degradation Alert"])

            return "\n".join(lines)

    def get_last_report(self):
        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            row = conn.execute("SELECT node_type, status, timestamp, checksum_sha256, fact, cause, risk, next_step, expected_result, contract_violations, enforced_mode, proof_level FROM evidence_reports ORDER BY id DESC LIMIT 1;").fetchone()
            if not row:
                return "Журнал отчётов пуст."
            node, stat, ts, chk, fact, cause, risk, nxt, exp, viol, mode, plevel = row
            v_list = json.loads(viol) if viol else []
            out = (
                f"========================================================\n"
                f"          🛡️ LAST A18 EVIDENCE REPORT // {node}\n"
                f"========================================================\n"
                f"СТАТУС:            {stat}\n"
                f"УРОВЕНЬ:           [{plevel}]\n"
                f"РЕЖИМ:             {mode.upper()}\n"
                f"ВРЕМЯ:             {ts}\n"
                f"CHECKSUM (SHA256): {chk[:16]}...\n\n"
                f"ФАКТ:              {fact}\n"
                f"ПРИЧИНА:           {cause}\n"
                f"РИСК:              {risk}\n"
                f"СЛЕДУЮЩИЙ ШАГ:     {nxt}\n"
                f"ОЖИДАНИЕ:          {exp}\n"
            )
            if v_list:
                out += "\n⚠️ НАРУШЕНИЯ:\n" + "\n".join(f" • {v}" for v in v_list) + "\n"
            out += "========================================================"
            return out

    def get_history(self, limit=5):
        with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
            rows = conn.execute("SELECT id, timestamp, node_type, status, proof_level, fact, checksum_sha256 FROM evidence_reports ORDER BY id DESC LIMIT ?;", (limit,)).fetchall()
            if not rows:
                return "История пуста."
            lines = ["📋 **История Evidence Gate:**\n"]
            for rid, ts, node, st, pl, fact, chk in rows:
                lines.append(f"• `#{rid}` [{ts}] **{node}** | `[{pl}]` **{st}** | SHA: `{chk[:8]}`\n  {fact[:80]}...")
            return "\n".join(lines)

    def live_check(self):
        ps = subprocess.run(["ps", "aux"], capture_output=True, text=True).stdout
        running_svcs = []
        target_svcs = [
            "radio_engine.py",
            "tubeteika_web_radio.py",
            "telegram_remote.py",
            "mesh_watchdog_v4.py",
            "utopia_mesh_server.py",
            "a18_dashboard_mesh_server.py",
        ]
        for svc in target_svcs:
            if svc in ps:
                running_svcs.append(svc)

        env_path = os.path.expanduser("~/AntiVavilon/config/.telegram.env")
        token = (
            os.getenv("SALES_BOT_TOKEN")
            or os.getenv("BOT_TOKEN")
            or os.getenv("TELEGRAM_BOT_TOKEN", "")
        )
        if not token and os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as ef:
                for line in ef:
                    if line.startswith("TELEGRAM_BOT_TOKEN="):
                        token = line.split("=", 1)[1].strip()
                        token = token.replace(chr(34), "").replace(chr(39), "")
                        break

        raw_evidence = "RUNNING_SERVICES: " + str(running_svcs) + chr(10) + "ENV_TOKEN_SET: " + str(bool(token))
        status = "PASS" if len(running_svcs) >= 3 else "DEGRADED"
        fact = "Активные службы локального узла: " + (", ".join(running_svcs) if running_svcs else "нет активных демонов") + "."
        cause = "Штатный мониторинг" if running_svcs else "Службы остановлены"
        risk = "Контур функционирует" if running_svcs else "Остановка автоматизации"
        next_step = "Поддерживать работу" if running_svcs else "av start / av restart"
        expected_result = "Все PID активны"

        return self.evaluate("LOCAL", status, fact, cause, risk, next_step, expected_result, raw_evidence, proof_level="VERIFIED")

def main():
    parser = argparse.ArgumentParser(description="A18 Evidence Gate Engine CLI")
    subparsers = parser.add_subparsers(dest="command")

    p_rep = subparsers.add_parser("report")
    p_rep.add_argument("--node", required=True, choices=["LOCAL", "REMOTE"])
    p_rep.add_argument("--status", required=True, choices=["PASS", "FAIL", "DEGRADED", "FROZEN"])
    p_rep.add_argument("--proof-level", default="FACT", choices=["FACT", "VERIFIED", "CYCLE", "HYPOTHESIS", "UNKNOWN"])
    p_rep.add_argument("--fact", required=True)
    p_rep.add_argument("--cause", default="")
    p_rep.add_argument("--risk", default="")
    p_rep.add_argument("--next", default="")
    p_rep.add_argument("--expected", default="")
    p_rep.add_argument("--evidence", default="")
    p_rep.add_argument("--mode", default="hard", choices=["soft", "hard"])

    subparsers.add_parser("last")
    subparsers.add_parser("stats")
    subparsers.add_parser("daily")
    subparsers.add_parser("weekly")
    subparsers.add_parser("compare")
    subparsers.add_parser("monthly")
    subparsers.add_parser("monthly-compare")
    p_hist = subparsers.add_parser("history")
    p_hist.add_argument("--limit", type=int, default=5)
    subparsers.add_parser("check-live")

    args = parser.parse_args()
    engine = EvidenceGateEngine(mode=getattr(args, "mode", "hard"))

    if args.command == "report":
        res = engine.evaluate(args.node, args.status, args.fact, args.cause, args.risk, args.next, args.expected, args.evidence, proof_level=args.proof_level)
        print(res["report_text"])
    elif args.command == "last":
        print(engine.get_last_report())
    elif args.command == "history":
        print(engine.get_history(args.limit))
    elif args.command == "stats":
        print(engine.get_stats())
    elif args.command == "daily":
        print(engine.get_daily_stats())
    elif args.command == "weekly":
        print(engine.get_weekly_stats())
    elif args.command == "compare":
        print(engine.get_weekly_comparison())
    elif args.command == "monthly":
        print(engine.get_monthly_stats())
    elif args.command == "monthly-compare":
        print(engine.get_monthly_comparison())
    elif args.command == "check-live":
        res = engine.live_check()
        print(res["report_text"])
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
