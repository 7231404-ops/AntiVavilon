import sys
from datetime import datetime, timezone
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine
from mustang_guard import MustangGuard
from agro_guard import AgroGuard
from energy_guard import EnergyGuard
from mineral_guard import MineralGuard
from cbdc_guard import CBDCGuard
from enforcement_guard import EnforcementGuard
from schema_guard import SchemaGuard
from telemetry_guard import TelemetryGuard

WORKDIR = Path.home() / "AntiVavilon"
LOG_DIR = WORKDIR / "reports" / "shifts"
LOG_DIR.mkdir(parents=True, exist_ok=True)

def generate_shift_report(shift_name: str):
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    
    # 1. Отраслевой аудит
    m_res = MustangGuard().inspect_and_audit()
    c_res = CBDCGuard().inspect_and_audit()
    a_res = AgroGuard().inspect_and_audit()
    e_res = EnergyGuard().inspect_and_audit()
    min_res = MineralGuard().inspect_and_audit()
    
    # 2. Аудит жизненного цикла предписаний и доказательств
    enf_res = EnforcementGuard().inspect_and_audit()
    
    # 3. Инфраструктурный аудит
    s_res = SchemaGuard(
        table_name="evidence_reports",
        required_columns={"raw_evidence": "''", "enforced_mode": "'hard'", "proof_level": "'FACT'"}
    ).inspect_and_verify()
    
    engine = EvidenceGateEngine(mode="hard")
    live_res = engine.live_check()
    daily_stats = engine.get_daily_stats()
    t_audit = TelemetryGuard().inspect_and_audit()
    t_text = f"Событий зафиксировано: {t_audit["total_events"]} | Статус: {t_audit["status"]}\nРаспределение: {t_audit.get("events", {})}"

    
    # Сводная матрица отклонений
    degraded_sectors = []
    if m_res['status'] != 'PASS': degraded_sectors.append("MUSTANG")
    if c_res['status'] != 'PASS': degraded_sectors.append("CBDC")
    if a_res['status'] != 'PASS': degraded_sectors.append("AGRO")
    if e_res['status'] != 'PASS': degraded_sectors.append("ENERGY")
    if min_res['status'] != 'PASS': degraded_sectors.append("MINERAL_CBAM")
    if enf_res['status'] == 'FAIL': degraded_sectors.append("ENFORCEMENT_INTEGRITY_FAIL")
    elif enf_res['status'] == 'DEGRADED': degraded_sectors.append("OPEN_DIRECTIVES_PENDING")
    
    risk_summary = f"⚠️ ОТКЛОНЕНИЯ В СЕКТОРАХ: {', '.join(degraded_sectors)}" if degraded_sectors else "✅ ВСЕ СЕКТОРА В ШТАТНОМ РЕЖИМЕ"
    
    report_content = (
        f"========================================================\n"
        f" 🛡️ A18 СУТОЧНЫЙ ОТЧЁТ // СМЕНА: {shift_name.upper()}\n"
        f" ВРЕМЯ ФИКСАЦИИ: {now_utc}\n"
        f" СВОДНЫЙ СТАТУС: {risk_summary}\n"
        f"========================================================\n\n"
        f"1. КОНТУР MUSTANG DEPOT / ТОБОЛ:\n{m_res['report_text']}\n\n"
        f"2. ЦИФРОВОЙ ТЕНГЕ (CBDCGuard):\n{c_res['report_text']}\n\n"
        f"3. АГРО-ТЕЛЕМЕТРИЯ (AgroGuard):\n{a_res['report_text']}\n\n"
        f"4. ЭНЕРГОБЕЗОПАСНОСТЬ И ТЭЦ (EnergyGuard):\n{e_res['report_text']}\n\n"
        f"5. МЕТАЛЛУРГИЯ CBAM И МИНЕРАЛЫ (MineralGuard):\n{min_res['report_text']}\n\n"
        f"6. КОНТРОЛЬ ДИРЕКТИВ И ДОКАЗАТЕЛЬСТВ (EnforcementGuard):\n{enf_res['report_text']}\n\n"
        f"7. СОСТОЯНИЕ SOVEREIGN DB (SchemaGuard):\n{s_res['report_text']}\n\n"
        f"8. МОНИТОРИНГ ДЕМОНОВ (Live-Check):\n{live_res['report_text']}\n\n" \
        f"9. ТЕЛЕМЕТРИЯ И РАДИО-102 (TelemetryGuard):\n{t_text}\n\n"
        f"10. СТАТИСТИКА ЗА СУТКИ:\n{daily_stats}\n"
        f"========================================================"
    )
    
    date_stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    out_file = LOG_DIR / f"shift_{date_stamp}_{shift_name}.log"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(report_content)
    print(f"\n✅ Консолидированный отчёт смены '{shift_name}' сохранён в {out_file}")

if __name__ == "__main__":
    shift = sys.argv[1] if len(sys.argv) > 1 else "MANUAL"
    generate_shift_report(shift)
