import json
from pathlib import Path
from a18_audit_reporter import A18AuditReporter
from a18_ad_generator import A18MediaAdGenerator

reports_dir = Path(__file__).parent.parent.parent / "reports"
reporter = A18AuditReporter(reports_dir)
ad_gen = A18MediaAdGenerator()

print("=" * 60)
print("     A18.SYSTEMS — STRESS TESTING REJECT & BLOCK FLOWS     ")
print("=" * 60)

# 1. Симуляция попытки атак / галлюцинации (Конфликтный контекст в КТЖ)
reject_report = reporter.generate_report(
    domain="RAIL_KTZ",
    case_id="STRESS_KTZ_ATTACK_002",
    query="Поддельный регламент интервала ТО",
    raw_payload={
        "chunks": ["CHK_FAKE_540"],
        "verification_status": "REJECTED",
        "conflict_flag": True
    }
)

print(f"\n[1] REJECT Audit Report Compiled: {reject_report.name}")

# 2. Симуляция комплаенс-отклонения в Финтехе (Нарушение AML)
fin_reject_report = reporter.generate_report(
    domain="FINTECH_NBRK",
    case_id="STRESS_FIN_AML_BLOCK_003",
    query="Транзакция без обязательной идентифицирующей подписи",
    raw_payload={
        "normative_sources": ["LAW_AML_2026"],
        "compliance_approved": False,
        "regulatory_mismatch": True
    }
)

print(f"[2] FINTECH BLOCK Audit Report Compiled: {fin_reject_report.name}")

# 3. Генерация медиа-пакета для заблокированной атак
block_ad = ad_gen.generate_ad_pack(
    domain="RAIL_KTZ",
    case_id="STRESS_KTZ_ATTACK_002",
    verified_fact="Блокировка попытки подмены регламента КТЖ"
)

print("\n" + "=" * 60)
print("AUTOMATED ALERT MEDIA PACK (FOR REJECTED / BLOCKED CASES)")
print("=" * 60)
print(f"Alert Pack Hash: {block_ad['media_pack_hash']}")
print(f"RU Alert:        {block_ad['scripts']['RU']}")
print(f"KZ Alert:        {block_ad['scripts']['KZ']}")
print(f"EN Alert:        {block_ad['scripts']['EN']}")
print("=" * 60)
