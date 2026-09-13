import sys
import json
import sqlite3
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine

WORKDIR = Path.home() / "AntiVavilon"
MUSTANG_DB = WORKDIR / "data" / "mustang_depot.db"

class AgroGuard:
    def __init__(self):
        self.engine = EvidenceGateEngine(mode="hard")

    def inspect_and_audit(self) -> dict:
        if not MUSTANG_DB.exists():
            return self.engine.evaluate(
                node_type="LOCAL",
                status="FAIL",
                fact=f"База агро-контура не найдена: {MUSTANG_DB}",
                cause="Отсутствие файла базы данных",
                risk="Срыв мониторинга агро-телеметрии",
                next_step="Восстановить БД из бэкапа",
                expected_result="Файл БД доступен",
                raw_evidence="FILE_MISSING: mustang_depot.db",
                proof_level="UNKNOWN"
            )

        with sqlite3.connect(MUSTANG_DB, timeout=5) as conn:
            cursor = conn.cursor()

            # УРОВЕНЬ 1: FACT (Проверка схемы agro_fields и agro_water_telemetry)
            cursor.execute("PRAGMA table_info(agro_fields);")
            f_cols = [r[1] for r in cursor.fetchall()]
            cursor.execute("PRAGMA table_info(agro_water_telemetry);")
            t_cols = [r[1] for r in cursor.fetchall()]

            if not f_cols or not t_cols:
                return self.engine.evaluate(
                    node_type="LOCAL",
                    status="FAIL",
                    fact="Агро-таблицы отсутствуют в mustang_depot.db",
                    cause="Схема агро-контура повреждена",
                    risk="Остановка агро-аналитики",
                    next_step="Выполнить миграцию схемы агро-сектора",
                    expected_result="Таблицы agro_fields и agro_water_telemetry активны",
                    raw_evidence="SCHEMA_MISSING: agro tables",
                    proof_level="UNKNOWN"
                )

            # УРОВЕНЬ 2: VERIFIED (Сбор метрик и выявление критических отклонений)
            cursor.execute("SELECT COUNT(*), COALESCE(SUM(area_ha), 0) FROM agro_fields;")
            fields_cnt, total_area = cursor.fetchone()

            cursor.execute("""
                SELECT 
                    COUNT(*),
                    AVG(soil_moisture_pct),
                    AVG(ndvi_index),
                    AVG(water_deficit_pct),
                    SUM(CASE WHEN water_deficit_pct > 35.0 OR soil_moisture_pct < 12.0 THEN 1 ELSE 0 END)
                FROM agro_water_telemetry;
            """)
            rec_cnt, avg_moist, avg_ndvi, avg_def, critical_cnt = cursor.fetchone()

            avg_moist = avg_moist or 0.0
            avg_ndvi = avg_ndvi or 0.0
            avg_def = avg_def or 0.0
            critical_cnt = critical_cnt or 0

            # УРОВЕНЬ 3: CYCLE (Проверка доступности транзакций)
            cycle_ok = False
            try:
                conn.execute("BEGIN TRANSACTION;")
                conn.execute("SELECT MAX(id) FROM agro_water_telemetry;")
                conn.rollback()
                cycle_ok = True
            except Exception as e:
                cycle_ok = False

        status = "DEGRADED" if critical_cnt > 0 else "PASS"
        proof_level = "CYCLE" if cycle_ok else "VERIFIED"

        fact_msg = (
            f"Агро-контур: Полей {fields_cnt} ед. ({total_area:,.1f} га). "
            f"Телеметрия: {rec_cnt} записей. Средняя влажность: {avg_moist:.1f}%, "
            f"NDVI: {avg_ndvi:.2f}, Дефицит воды: {avg_def:.1f}%. "
            f"Критических аномалий: {critical_cnt}."
        )

        cause = "Штатный мониторинг агро-телеметрии" if status == "PASS" else "Обнаружен критический дефицит влаги на полях"
        risk = "Рисков для урожая не выявлено" if status == "PASS" else "Риск снижения урожайности на критических участках"
        next_step = "Поддерживать режим" if status == "PASS" else "Активировать протокол точечного орошения"
        
        raw_art = (
            f"FIELDS_COUNT: {fields_cnt}\n"
            f"TOTAL_AREA_HA: {total_area}\n"
            f"TELEMETRY_RECORDS: {rec_cnt}\n"
            f"AVG_SOIL_MOISTURE: {avg_moist:.2f}\n"
            f"AVG_NDVI: {avg_ndvi:.2f}\n"
            f"AVG_WATER_DEFICIT: {avg_def:.2f}\n"
            f"CRITICAL_FIELDS_COUNT: {critical_cnt}\n"
            f"CYCLE_TRANSACTION: {cycle_ok}"
        )

        return self.engine.evaluate(
            node_type="LOCAL",
            status=status,
            fact=fact_msg,
            cause=cause,
            risk=risk,
            next_step=next_step,
            expected_result="Показатели влажности и NDVI в пределах агрономической нормы",
            raw_evidence=raw_art,
            proof_level=proof_level
        )

if __name__ == "__main__":
    guard = AgroGuard()
    res = guard.inspect_and_audit()
    print(res["report_text"])
