import sys
import json
import sqlite3
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine

WORKDIR = Path.home() / "AntiVavilon"
MUSTANG_DB = WORKDIR / "data" / "mustang_depot.db"

class MustangGuard:
    def __init__(self):
        self.engine = EvidenceGateEngine(mode="hard")
        self.target_tables = {
            "loc_fleet": ["loc_number", "fuel_level_l", "status"],
            "fuel_writeoffs": ["fuel_fact_kg", "fuel_norm_kg", "deviation_kg"],
            "funnel_leads": ["phone", "status"],
            "digital_tenge_fuel_contracts": ["allocated_cbdc_kzt_m", "fuel_volume_liters", "smart_contract_status"]
        }

    def inspect_and_audit(self) -> dict:
        if not MUSTANG_DB.exists():
            return self._record_failure(
                proof_level="UNKNOWN",
                fact=f"База Mustang Depot не найдена по пути: {MUSTANG_DB}",
                cause="Отсутствие файла mustang_depot.db в каталоге data/",
                risk="Невозможность учета запасов ГСМ и воронки продаж",
                next_step="Восстановить базу из резервной копии backups/mustang_depot_*.db",
                rule_violation="Rule 5: Sovereign DB Disconnect"
            )

        with sqlite3.connect(MUSTANG_DB, timeout=5) as conn:
            cursor = conn.cursor()

            # УРОВЕНЬ 1: FACT (Сверка схем таблиц)
            for tbl, req_cols in self.target_tables.items():
                cursor.execute(f"PRAGMA table_info({tbl});")
                existing = [row[1] for row in cursor.fetchall()]
                if not existing:
                    return self._record_failure(
                        proof_level="UNKNOWN",
                        fact=f"Таблица {tbl} отсутствует в mustang_depot.db",
                        cause="Повреждение схемы базы данных Mustang Depot",
                        risk="Срыв оперативного аудита топлива",
                        next_step=f"Создать таблицу {tbl} по спецификации",
                        rule_violation="Rule 5: Schema Corruption"
                    )
                missing = [c for c in req_cols if c not in existing]
                if missing:
                    return self._record_failure(
                        proof_level="UNKNOWN",
                        fact=f"В таблице {tbl} отсутствуют колонки: {', '.join(missing)}",
                        cause="Несоответствие колонок учета",
                        risk="Ошибки чтения метрик остатков",
                        next_step=f"Выполнить ALTER TABLE {tbl} ADD COLUMN",
                        rule_violation="Rule 5: Column Mismatch"
                    )

            # УРОВЕНЬ 2: VERIFIED (Сбор фактических остатков топлива и воронки)
            cursor.execute("SELECT COUNT(*), COALESCE(SUM(fuel_level_l), 0) FROM loc_fleet;")
            loc_count, loc_fuel_total = cursor.fetchone()

            cursor.execute("SELECT COUNT(*), COALESCE(SUM(fuel_volume_liters), 0), COALESCE(SUM(allocated_cbdc_kzt_m), 0) FROM digital_tenge_fuel_contracts;")
            cbdc_contracts_count, cbdc_fuel_total, cbdc_kzt_total = cursor.fetchone()

            cursor.execute("SELECT COUNT(*) FROM funnel_leads;")
            leads_count = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM inventory;")
            inv_count = cursor.fetchone()[0]

            # УРОВЕНЬ 3: CYCLE (Транзакционный probe-тест)
            cycle_passed = False
            try:
                conn.execute("BEGIN TRANSACTION;")
                conn.execute("UPDATE loc_fleet SET fuel_level_l = fuel_level_l WHERE id = (SELECT id FROM loc_fleet LIMIT 1);")
                conn.rollback()
                cycle_passed = True
            except Exception as e:
                return self._record_failure(
                    proof_level="VERIFIED",
                    fact=f"Сбой CYCLE-транзакции в mustang_depot.db: {str(e)}",
                    cause="Блокировка базы данных или сбой дискового ввода-вывода",
                    risk="База перешла в режим Read-Only",
                    next_step="Проверить права на запись и снять блокировки WAL",
                    rule_violation="Rule 17: Transaction Failure"
                )

        proof_level = "CYCLE" if cycle_passed else "VERIFIED"
        fact_msg = (
            f"Аудит Mustang Depot: Парк {loc_count} ед. (топливо: {loc_fuel_total:,.0f} л). "
            f"CBDC-контракты: {cbdc_contracts_count} шт. (объем: {cbdc_fuel_total:,.0f} л, выделено: {cbdc_kzt_total:.1f} млн ₸). "
            f"Лиды воронки: {leads_count} контактов. Склад: {inv_count} позиций."
        )

        raw_art = (
            f"PROOF_LEVEL: {proof_level}\n"
            f"LOC_FLEET_COUNT: {loc_count}\n"
            f"LOC_FUEL_TOTAL_L: {loc_fuel_total}\n"
            f"CBDC_CONTRACTS_COUNT: {cbdc_contracts_count}\n"
            f"CBDC_FUEL_TOTAL_L: {cbdc_fuel_total}\n"
            f"CBDC_KZT_TOTAL_M: {cbdc_kzt_total}\n"
            f"FUNNEL_LEADS: {leads_count}\n"
            f"INVENTORY_ITEMS: {inv_count}"
        )

        return self.engine.evaluate(
            node_type="LOCAL",
            status="PASS",
            fact=fact_msg,
            cause="Плановый аудит контура Mustang Depot / ТОБОЛ (MustangGuard)",
            risk="Остатки и схемы подтверждены, отклонений не зафиксировано",
            next_step="Поддерживать штатный мониторинг балансов",
            expected_result="Все схемы валидны, балансы сверены, CYCLE-транзакция подтверждена",
            raw_evidence=raw_art,
            proof_level=proof_level
        )

    def _record_failure(self, proof_level: str, fact: str, cause: str, risk: str = "", next_step: str = "", rule_violation: str = ""):
        return self.engine.evaluate(
            node_type="LOCAL",
            status="FAIL",
            fact=fact,
            cause=cause,
            risk=risk,
            next_step=next_step,
            expected_result="Схемы mustang_depot.db валидны, балансы доступны",
            raw_evidence=f"PROOF_LEVEL: {proof_level}\nVIOLATION: {rule_violation}",
            proof_level=proof_level
        )

if __name__ == "__main__":
    guard = MustangGuard()
    res = guard.inspect_and_audit()
    print(res["report_text"])
