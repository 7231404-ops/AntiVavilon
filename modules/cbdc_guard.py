import sys
import json
import sqlite3
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine

WORKDIR = Path.home() / "AntiVavilon"
MUSTANG_DB = WORKDIR / "data" / "mustang_depot.db"

class CBDCGuard:
    def __init__(self):
        self.engine = EvidenceGateEngine(mode="hard")

    def inspect_and_audit(self) -> dict:
        if not MUSTANG_DB.exists():
            return self.engine.evaluate(
                node_type="LOCAL",
                status="FAIL",
                fact=f"База цифровых контрактов не найдена: {MUSTANG_DB}",
                cause="Отсутствие файла mustang_depot.db",
                risk="Срыв аудита расходования цифрового тенге (CBDC)",
                next_step="Восстановить БД из бэкапа",
                expected_result="Файл базы данных доступен",
                raw_evidence="FILE_MISSING: mustang_depot.db",
                proof_level="UNKNOWN"
            )

        with sqlite3.connect(MUSTANG_DB, timeout=5) as conn:
            cursor = conn.cursor()

            # УРОВЕНЬ 1: FACT (Проверка схемы digital_tenge_fuel_contracts)
            cursor.execute("PRAGMA table_info(digital_tenge_fuel_contracts);")
            cols = [r[1] for r in cursor.fetchall()]

            req_cols = ["contract_id", "allocated_cbdc_kzt_m", "spent_cbdc_kzt_m", "smart_contract_status", "telemetry_match_pct", "blocked_leakage_kzt_m"]
            missing = [c for c in req_cols if c not in cols]
            if missing:
                return self.engine.evaluate(
                    node_type="LOCAL",
                    status="FAIL",
                    fact=f"В таблице digital_tenge_fuel_contracts отсутствуют колонки: {', '.join(missing)}",
                    cause="Несоответствие схемы смарт-контрактов CBDC",
                    risk="Ошибки расчёта балансов целевого тенге",
                    next_step="Выполнить миграцию таблицы CBDC",
                    expected_result="Все обязательные поля присутствуют",
                    raw_evidence=f"MISSING_COLUMNS: {missing}",
                    proof_level="UNKNOWN"
                )

            # УРОВЕНЬ 2: VERIFIED (Анализ перерасходов, телеметрии и предотвращенных утечек)
            cursor.execute("""
                SELECT 
                    COUNT(*),
                    COALESCE(SUM(allocated_cbdc_kzt_m), 0),
                    COALESCE(SUM(spent_cbdc_kzt_m), 0),
                    COALESCE(SUM(fuel_volume_liters), 0),
                    AVG(telemetry_match_pct),
                    COALESCE(SUM(blocked_leakage_kzt_m), 0),
                    SUM(CASE WHEN spent_cbdc_kzt_m > allocated_cbdc_kzt_m THEN 1 ELSE 0 END),
                    SUM(CASE WHEN telemetry_match_pct < 95.0 THEN 1 ELSE 0 END)
                FROM digital_tenge_fuel_contracts;
            """)
            (cnt, total_alloc, total_spent, total_liters, avg_match, 
             blocked_leak, overspend_cnt, mismatch_cnt) = cursor.fetchone()

            cnt = cnt or 0
            total_alloc = total_alloc or 0.0
            total_spent = total_spent or 0.0
            total_liters = total_liters or 0.0
            avg_match = avg_match or 0.0
            blocked_leak = blocked_leak or 0.0
            overspend_cnt = overspend_cnt or 0
            mismatch_cnt = mismatch_cnt or 0

            # УРОВЕНЬ 3: CYCLE (Проверка транзакционной целостности)
            cycle_ok = False
            try:
                conn.execute("BEGIN TRANSACTION;")
                conn.execute("SELECT MAX(rowid) FROM digital_tenge_fuel_contracts;")
                conn.rollback()
                cycle_ok = True
            except Exception:
                cycle_ok = False

        status = "FAIL" if overspend_cnt > 0 else ("DEGRADED" if mismatch_cnt > 0 else "PASS")
        proof_level = "CYCLE" if cycle_ok else "VERIFIED"

        fact_msg = (
            f"Смарт-контракты CBDC: {cnt} шт. (выделено: {total_alloc:.1f} млн ₸, израсходовано: {total_spent:.1f} млн ₸). "
            f"Топливный объём: {total_liters:,.0f} л. Сверка телеметрии: {avg_match:.1f}%. "
            f"Заблокировано нецелевых утечек: {blocked_leak:.1f} млн ₸. "
            f"Перерасходов: {overspend_cnt}, расхождений телеметрии: {mismatch_cnt}."
        )

        if status == "FAIL":
            cause = f"Зафиксирован факт превышения лимита выделенных средств по {overspend_cnt} смарт-контрактам"
            risk = "Прямой финансовый ущерб и нарушение протокола целевого расходования Digital Tenge"
            next_step = "Блокировать выплаты по контрактам и провести камеральную проверку"
        elif status == "DEGRADED":
            cause = f"Обнаружено {mismatch_cnt} контрактов с расхождением датчиков телеметрии расхода топлива"
            risk = "Риск несанкционированного слива или манипуляций с одометрами"
            next_step = "Направить выездную группу аудита датчиков расхода топлива"
        else:
            cause = "Штатное исполнение смарт-контрактов цифрового тенге"
            risk = "Финансовых и телеметрических отклонений не зафиксировано"
            next_step = "Продолжать автоматический контроль списаний"

        raw_art = (
            f"CONTRACTS_COUNT: {cnt}\n"
            f"ALLOCATED_KZT_M: {total_alloc:.2f}\n"
            f"SPENT_KZT_M: {total_spent:.2f}\n"
            f"FUEL_LITERS_TOTAL: {total_liters}\n"
            f"AVG_TELEMETRY_MATCH: {avg_match:.2f}\n"
            f"BLOCKED_LEAKAGE_KZT_M: {blocked_leak:.2f}\n"
            f"OVERSPEND_COUNT: {overspend_cnt}\n"
            f"MISMATCH_COUNT: {mismatch_cnt}\n"
            f"CYCLE_TRANSACTION: {cycle_ok}"
        )

        return self.engine.evaluate(
            node_type="LOCAL",
            status=status,
            fact=fact_msg,
            cause=cause,
            risk=risk,
            next_step=next_step,
            expected_result="Расходование строго в пределах лимита, телеметрия совпадает >= 95%",
            raw_evidence=raw_art,
            proof_level=proof_level
        )

if __name__ == "__main__":
    guard = CBDCGuard()
    res = guard.inspect_and_audit()
    print(res["report_text"])
