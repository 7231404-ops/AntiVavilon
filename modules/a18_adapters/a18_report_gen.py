import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).parent.parent.parent / "a18_audit_log.db"
REPORT_PATH = Path(__file__).parent.parent.parent / "reports" / "SECURITY_AUDIT_REPORT.md"

def generate_report():
    if not DB_PATH.exists():
        print("⚠️ Нет данных для отчета.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT timestamp, domain, verdict, decision, matched_rule, query, reason, evidence_hash FROM audit_logs ORDER BY id DESC LIMIT 50")
    rows = cursor.fetchall()
    conn.close()

    report_content = f"""# 🛡️ A18.SYSTEMS — SOVEREIGN AUDIT REPORT
**Дата формирования:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}  
**Ядро:** EvaluatorOracle v0.8 (Frozen Core)  
**Статус:** Verified & Sealed  

---

## 📋 Реестр последних зафиксированных вердиктов (Top 50)

| Timestamp | Domain | Verdict | Decision | Matched Rule | Evidence Hash |
|-----------|--------|---------|----------|--------------|---------------|
"""
    for r in rows:
        ts, domain, verdict, decision, rule, q, reason, ev_hash = r
        rule_str = rule if rule else "N/A"
        report_content += f"| {ts[:19]} | {domain} | **{verdict}** | `{decision}` | {rule_str} | `{ev_hash[:12]}...` |\n"

    report_content += "\n---\n*Отчёт сгенерирован автоматически движком A18.SYSTEMS Sovereign Engine.*\n"

    # Каноническая запись через open()
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(f"📄 Отчет по безопасности успешно сгенерирован: {REPORT_PATH}")

if __name__ == "__main__":
    generate_report()
