import sys
import sqlite3
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine

WORKDIR = Path.home() / "AntiVavilon"
DB_PATH = WORKDIR / "antivavilon.db"

class SchemaGuard:
    def __init__(self, table_name: str, required_columns: dict):
        self.table_name = table_name
        self.required_columns = required_columns
        self.engine = EvidenceGateEngine(mode="hard")

    def inspect_and_verify(self) -> dict:
        if not DB_PATH.exists():
            return self._record_failure("UNKNOWN", "База данных не найдена", f"Файл {DB_PATH} отсутствует")

        with sqlite3.connect(DB_PATH, timeout=5) as conn:
            cursor = conn.cursor()
            
            # УРОВЕНЬ 1: FACT (PRAGMA table_info)
            cursor.execute(f"PRAGMA table_info({self.table_name});")
            existing_cols = {row[1]: {"type": row[2], "dflt": row[4]} for row in cursor.fetchall()}
            
            missing_cols = [col for col in self.required_columns if col not in existing_cols]
            if missing_cols:
                return self._record_failure(
                    proof_level="UNKNOWN",
                    fact=f"Отсутствуют колонки в таблице {self.table_name}: {', '.join(missing_cols)}",
                    cause="Несоответствие схемы SQLite фактическому коду (Sovereign DB violation)",
                    risk="Падение запросов INSERT/SELECT в движке Evidence Gate",
                    next_step=f"Выполнить ALTER TABLE {self.table_name} ADD COLUMN для недостающих полей",
                    rule_violation="Rule 5: Sovereign DB Schema Mismatch"
                )

            # УРОВЕНЬ 2: VERIFIED (Чтение дефолтов)
            cols_query = ", ".join(self.required_columns.keys())
            cursor.execute(f"SELECT id, {cols_query} FROM {self.table_name} ORDER BY id DESC LIMIT 1;")
            last_row = cursor.fetchone()

            # УРОВЕНЬ 3: CYCLE (Тестовая транзакция с откатом)
            test_id = last_row[0] if last_row else None
            cycle_passed = False
            if test_id:
                try:
                    conn.execute("BEGIN TRANSACTION;")
                    conn.execute(f"UPDATE {self.table_name} SET {list(self.required_columns.keys())[0]} = 'guard_probe' WHERE id = ?;", (test_id,))
                    conn.rollback()
                    cycle_passed = True
                except Exception as e:
                    return self._record_failure(
                        proof_level="VERIFIED",
                        fact=f"Схема существует, но сбой на этапе CYCLE UPDATE/ROLLBACK: {str(e)}",
                        cause="Блокировка базы или нарушение ограничений целостности",
                        risk="Невозможность фиксации новых отчетов",
                        next_step="Проверить файловые блокировки базы данных",
                        rule_violation="Rule 17: Reproducibility Failure"
                    )

        proof_level = "CYCLE" if cycle_passed else "VERIFIED"
        fact_msg = f"Таблица {self.table_name} верифицирована. Колонки {list(self.required_columns.keys())} активны."
        raw_art = f"PROOF_LEVEL: {proof_level}\nCOLUMNS: {existing_cols}\nVERIFIED_AT_ID: {test_id}"
        
        return self.engine.evaluate(
            node_type="LOCAL",
            status="PASS",
            fact=fact_msg,
            cause="Плановый аудит схемы данных (Schema Guard)",
            risk="Целостность данных подтверждена",
            next_step="Поддерживать штатный режим работы",
            expected_result="3 уровня проверок (FACT/VERIFIED/CYCLE) пройдены успешно",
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
            expected_result="Все целевые поля присутствуют и валидны",
            raw_evidence=f"PROOF_LEVEL: {proof_level}\nVIOLATION: {rule_violation}",
            proof_level=proof_level
        )

if __name__ == "__main__":
    guard = SchemaGuard(
        table_name="evidence_reports",
        required_columns={
            "raw_evidence": "''",
            "enforced_mode": "'hard'",
            "proof_level": "'FACT'"
        }
    )
    result = guard.inspect_and_verify()
    print(result["report_text"])
