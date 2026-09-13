import sys
import json
import sqlite3
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine

WORKDIR = Path.home() / "AntiVavilon"
MUSTANG_DB = WORKDIR / "data" / "mustang_depot.db"

class EnergyGuard:
    def __init__(self):
        self.engine = EvidenceGateEngine(mode="hard")

    def inspect_and_audit(self) -> dict:
        if not MUSTANG_DB.exists():
            return self.engine.evaluate(
                node_type="LOCAL",
                status="FAIL",
                fact=f"База энергоконтура не найдена: {MUSTANG_DB}",
                cause="Отсутствие файла mustang_depot.db",
                risk="Срыв аудита ТЭЦ и тарифов",
                next_step="Восстановить БД из резервной копии",
                expected_result="Файл базы данных доступен",
                raw_evidence="FILE_MISSING: mustang_depot.db",
                proof_level="UNKNOWN"
            )

        with sqlite3.connect(MUSTANG_DB, timeout=5) as conn:
            cursor = conn.cursor()

            # УРОВЕНЬ 1: FACT (Проверка схемы таблиц энергетики)
            cursor.execute("PRAGMA table_info(chp_heating_telemetry);")
            chp_cols = [r[1] for r in cursor.fetchall()]
            cursor.execute("PRAGMA table_info(power_tariff_optimization);")
            tariff_cols = [r[1] for r in cursor.fetchall()]

            if not chp_cols or not tariff_cols:
                return self.engine.evaluate(
                    node_type="LOCAL",
                    status="FAIL",
                    fact="Таблицы энергетики отсутствуют в mustang_depot.db",
                    cause="Схема энергоконтура повреждена",
                    risk="Остановка мониторинга энергобезопасности",
                    next_step="Создать таблицы chp_heating_telemetry и power_tariff_optimization",
                    expected_result="Таблицы энергетики активны",
                    raw_evidence="SCHEMA_MISSING: energy tables",
                    proof_level="UNKNOWN"
                )

            # УРОВЕНЬ 2: VERIFIED (Сбор телеметрии ТЭЦ и расчет рисков)
            cursor.execute("""
                SELECT 
                    COUNT(*),
                    AVG(wear_and_tear_pct),
                    AVG(failure_probability_pct),
                    AVG(vibration_velocity_mms),
                    COALESCE(SUM(prevented_loss_kzt_m), 0),
                    SUM(CASE WHEN failure_probability_pct > 25.0 OR wear_and_tear_pct > 70.0 OR vibration_velocity_mms > 7.1 THEN 1 ELSE 0 END)
                FROM chp_heating_telemetry;
            """)
            chp_cnt, avg_wear, avg_fail_prob, avg_vib, total_prevented_kzt_m, critical_chp_cnt = cursor.fetchone()

            chp_cnt = chp_cnt or 0
            avg_wear = avg_wear or 0.0
            avg_fail_prob = avg_fail_prob or 0.0
            avg_vib = avg_vib or 0.0
            critical_chp_cnt = critical_chp_cnt or 0

            # Анализ тарифов
            cursor.execute("""
                SELECT 
                    COUNT(*),
                    COALESCE(SUM(monthly_consumption_kwh), 0),
                    COALESCE(SUM(monthly_savings_kzt_m), 0)
                FROM power_tariff_optimization;
            """)
            tariff_cnt, total_kwh, total_savings_m = cursor.fetchone()
            tariff_cnt = tariff_cnt or 0

            # УРОВЕНЬ 3: CYCLE (Проверка транзакционной целостности)
            cycle_ok = False
            try:
                conn.execute("BEGIN TRANSACTION;")
                conn.execute("SELECT MAX(id) FROM chp_heating_telemetry;")
                conn.rollback()
                cycle_ok = True
            except Exception:
                cycle_ok = False

        status = "DEGRADED" if critical_chp_cnt > 0 else "PASS"
        proof_level = "CYCLE" if cycle_ok else "VERIFIED"

        fact_msg = (
            f"Энергоконтур: ТЭЦ/котельных {chp_cnt} ед. (износ: {avg_wear:.1f}%, виброскорость: {avg_vib:.2f} мм/с, "
            f"риск отказа: {avg_fail_prob:.1f}%). Критических станций: {critical_chp_cnt}. "
            f"Предотвращенный ущерб: {total_prevented_kzt_m:.1f} млн ₸. "
            f"Тарифных объектов: {tariff_cnt} (потребление: {total_kwh:,.0f} кВт·ч, экономия: {total_savings_m:.1f} млн ₸)."
        )

        cause = "Штатный мониторинг энергосистем" if status == "PASS" else f"Обнаружено {critical_chp_cnt} объектов ТЭЦ с критическим риском аварии"
        risk = "Энергосеть функционирует стабильно" if status == "PASS" else "Риск технологического сбоя/остановки теплоснабжения"
        next_step = "Поддерживать штатный мониторинг" if status == "PASS" else "Направить регламент техобслуживания на критические станции"

        raw_art = (
            f"CHP_OBJECTS_COUNT: {chp_cnt}\n"
            f"AVG_WEAR_PCT: {avg_wear:.2f}\n"
            f"AVG_FAILURE_PROB_PCT: {avg_fail_prob:.2f}\n"
            f"AVG_VIBRATION_VELOCITY: {avg_vib:.2f}\n"
            f"CRITICAL_CHP_COUNT: {critical_chp_cnt}\n"
            f"TARIFF_OBJECTS_COUNT: {tariff_cnt}\n"
            f"TOTAL_SAVINGS_KZT_M: {total_savings_m:.2f}\n"
            f"CYCLE_TRANSACTION: {cycle_ok}"
        )

        return self.engine.evaluate(
            node_type="LOCAL",
            status=status,
            fact=fact_msg,
            cause=cause,
            risk=risk,
            next_step=next_step,
            expected_result="Показатели износа и вибрации ТЭЦ в пределах технологической нормы",
            raw_evidence=raw_art,
            proof_level=proof_level
        )

if __name__ == "__main__":
    guard = EnergyGuard()
    res = guard.inspect_and_audit()
    print(res["report_text"])
