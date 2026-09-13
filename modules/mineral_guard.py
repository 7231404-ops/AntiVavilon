import sys
import json
import sqlite3
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine

WORKDIR = Path.home() / "AntiVavilon"
MUSTANG_DB = WORKDIR / "data" / "mustang_depot.db"

class MineralGuard:
    def __init__(self):
        self.engine = EvidenceGateEngine(mode="hard")

    def inspect_and_audit(self) -> dict:
        if not MUSTANG_DB.exists():
            return self.engine.evaluate(
                node_type="LOCAL",
                status="FAIL",
                fact=f"База минерального контура не найдена: {MUSTANG_DB}",
                cause="Отсутствие файла базы данных",
                risk="Срыв аудита CBAM и минеральных активов",
                next_step="Восстановить БД из резервной копии",
                expected_result="Файл базы данных доступен",
                raw_evidence="FILE_MISSING: mustang_depot.db",
                proof_level="UNKNOWN"
            )

        with sqlite3.connect(MUSTANG_DB, timeout=5) as conn:
            cursor = conn.cursor()

            # УРОВЕНЬ 1: FACT (Проверка схемы CBAM и минералов)
            cursor.execute("PRAGMA table_info(cbam_metallurgy_registry);")
            cbam_cols = [r[1] for r in cursor.fetchall()]
            cursor.execute("PRAGMA table_info(critical_minerals_registry);")
            min_cols = [r[1] for r in cursor.fetchall()]

            if not cbam_cols or not min_cols:
                return self.engine.evaluate(
                    node_type="LOCAL",
                    status="FAIL",
                    fact="Таблицы минерального контура отсутствуют в mustang_depot.db",
                    cause="Схема CBAM/минералов повреждена",
                    risk="Остановка климатического и минерального комплаенса",
                    next_step="Создать таблицы cbam_metallurgy_registry и critical_minerals_registry",
                    expected_result="Таблицы активны",
                    raw_evidence="SCHEMA_MISSING: cbam/minerals tables",
                    proof_level="UNKNOWN"
                )

            # УРОВЕНЬ 2: VERIFIED (Сбор метрик выбросов CBAM и проверка превышений)
            cursor.execute("""
                SELECT 
                    COUNT(*),
                    COALESCE(SUM(volume_tons), 0),
                    AVG(specific_emissions_tco2_per_ton),
                    AVG(eu_benchmark_tco2_per_ton),
                    SUM(CASE WHEN specific_emissions_tco2_per_ton > eu_benchmark_tco2_per_ton THEN 1 ELSE 0 END)
                FROM cbam_metallurgy_registry;
            """)
            cbam_lots_cnt, total_metal_tons, avg_specific_co2, avg_eu_bench, excess_lots_cnt = cursor.fetchone()

            cbam_lots_cnt = cbam_lots_cnt or 0
            total_metal_tons = total_metal_tons or 0.0
            avg_specific_co2 = avg_specific_co2 or 0.0
            avg_eu_bench = avg_eu_bench or 0.0
            excess_lots_cnt = excess_lots_cnt or 0

            # Анализ критических минералов
            cursor.execute("""
                SELECT 
                    COUNT(*),
                    COALESCE(SUM(reserves_tons), 0),
                    COALESCE(SUM(estimated_capex_usd_m), 0)
                FROM critical_minerals_registry;
            """)
            min_cnt, total_reserves, total_capex = cursor.fetchone()
            min_cnt = min_cnt or 0
            total_reserves = total_reserves or 0.0
            total_capex = total_capex or 0.0

            # УРОВЕНЬ 3: CYCLE (Проверка транзакционной целостности)
            cycle_ok = False
            try:
                conn.execute("BEGIN TRANSACTION;")
                conn.execute("SELECT MAX(rowid) FROM cbam_metallurgy_registry;")
                conn.rollback()
                cycle_ok = True
            except Exception:
                cycle_ok = False

        status = "DEGRADED" if excess_lots_cnt > 0 else "PASS"
        proof_level = "CYCLE" if cycle_ok else "VERIFIED"

        fact_msg = (
            f"Минерально-углеродный контур: Металлургия {cbam_lots_cnt} партий ({total_metal_tons:,.0f} т). "
            f"Средняя углеродоёмкость: {avg_specific_co2:.2f} tCO₂/т (EU-бенчмарк: {avg_eu_bench:.2f} tCO₂/т). "
            f"Партий с превышением углеродного лимита: {excess_lots_cnt}. "
            f"Критические минералы: {min_cnt} месторождений (запасы: {total_reserves:,.0f} т, CAPEX: ${total_capex:.1f}M)."
        )

        cause = "Штатный мониторинг CBAM и запасов минералов" if status == "PASS" else f"Обнаружено {excess_lots_cnt} металлургических партий с превышением углеродного бенчмарка ЕС"
        risk = "Полное соответствие экспортным стандартам" if status == "PASS" else "Риск наложения трансграничного углеродного налога (CBAM Penalty) при экспорте"
        next_step = "Поддерживать производственный комплаенс" if status == "PASS" else "Запустить аудит декарбонизации и внедрение улавливания Scope 1/2"

        raw_art = (
            f"CBAM_LOTS_COUNT: {cbam_lots_cnt}\n"
            f"TOTAL_METAL_TONS: {total_metal_tons}\n"
            f"AVG_SPECIFIC_CO2: {avg_specific_co2:.2f}\n"
            f"AVG_EU_BENCHMARK: {avg_eu_bench:.2f}\n"
            f"EXCESS_LOTS_COUNT: {excess_lots_cnt}\n"
            f"MINERAL_DEPOSITS_COUNT: {min_cnt}\n"
            f"TOTAL_RESERVES_TONS: {total_reserves}\n"
            f"TOTAL_CAPEX_USD_M: {total_capex:.2f}\n"
            f"CYCLE_TRANSACTION: {cycle_ok}"
        )

        return self.engine.evaluate(
            node_type="LOCAL",
            status=status,
            fact=fact_msg,
            cause=cause,
            risk=risk,
            next_step=next_step,
            expected_result="Удельные выбросы металлургии ниже или равны европейскому бенчмарку",
            raw_evidence=raw_art,
            proof_level=proof_level
        )

if __name__ == "__main__":
    guard = MineralGuard()
    res = guard.inspect_and_audit()
    print(res["report_text"])
