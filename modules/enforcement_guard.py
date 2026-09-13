import sys
import hashlib
import sqlite3
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine

WORKDIR = Path.home() / "AntiVavilon"
AV_DB = WORKDIR / "antivavilon.db"
ACTS_DIR = WORKDIR / "reports" / "evidence_acts"
ACTS_DIR.mkdir(parents=True, exist_ok=True)

class EnforcementGuard:
    def __init__(self):
        self.engine = EvidenceGateEngine(mode="hard")

    def inspect_and_audit(self) -> dict:
        if not AV_DB.exists():
            return self.engine.evaluate(
                node_type="LOCAL",
                status="FAIL",
                fact=f"Реестр antivavilon.db не найден: {AV_DB}",
                cause="Отсутствие файла базы данных",
                risk="Срыв аудита жизненного цикла предписаний",
                next_step="Восстановить БД из резервной копии",
                expected_result="База данных доступна",
                raw_evidence="FILE_MISSING: antivavilon.db",
                proof_level="UNKNOWN"
            )

        with sqlite3.connect(AV_DB, timeout=5) as conn:
            cursor = conn.cursor()

            # 1. Проверка схемы
            cursor.execute("PRAGMA table_info(enforcement_directives);")
            cols = [r[1] for r in cursor.fetchall()]
            if not cols:
                return self.engine.evaluate(
                    node_type="LOCAL",
                    status="FAIL",
                    fact="Таблица enforcement_directives отсутствует",
                    cause="Схема реестра предписаний не инициализирована",
                    risk="Невозможно отслеживать жизненный цикл директив",
                    next_step="Инициализировать схему enforcement_directives",
                    expected_result="Таблица активна",
                    raw_evidence="TABLE_MISSING: enforcement_directives",
                    proof_level="UNKNOWN"
                )

            # 2. Метрики жизненного цикла
            cursor.execute("""
                SELECT 
                    COUNT(*),
                    SUM(CASE WHEN lifecycle_status = 'DIRECTIVE_GENERATED' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN lifecycle_status = 'AUTHORIZED' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN lifecycle_status = 'EXECUTED_PENDING_EVIDENCE' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN lifecycle_status = 'VERIFIED' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN lifecycle_status != 'VERIFIED' AND priority = 'CRITICAL' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN lifecycle_status != 'VERIFIED' AND priority = 'URGENT' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN lifecycle_status != 'VERIFIED' AND priority = 'HIGH' THEN 1 ELSE 0 END)
                FROM enforcement_directives;
            """)
            (total_cnt, gen_cnt, auth_cnt, exec_cnt, ver_cnt, 
             crit_open, urg_open, high_open) = cursor.fetchone()

            total_cnt = total_cnt or 0
            gen_cnt = gen_cnt or 0
            auth_cnt = auth_cnt or 0
            exec_cnt = exec_cnt or 0
            ver_cnt = ver_cnt or 0
            crit_open = crit_open or 0
            urg_open = urg_open or 0
            high_open = high_open or 0

            # 3. Физическая верификация артефактов закрытия (VERIFIED records)
            cursor.execute("""
                SELECT directive_id, post_evidence_sha 
                FROM enforcement_directives 
                WHERE lifecycle_status = 'VERIFIED';
            """)
            verified_rows = cursor.fetchall()

        missing_artifacts = 0
        invalid_sha = 0
        verified_shas_on_disk = {}

        for d_id, stored_sha in verified_rows:
            # Ищем файл акта, привязанный к директиве
            matching_files = list(ACTS_DIR.glob(f"*{d_id}*"))
            if not matching_files:
                # Если по имени не нашли, ищем по хешу содержимого
                matching_files = [f for f in ACTS_DIR.glob("*") if f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == stored_sha]

            if not matching_files:
                missing_artifacts += 1
                continue

            target_file = matching_files[0]
            content = target_file.read_bytes()
            if len(content) == 0:
                missing_artifacts += 1
                continue

            actual_sha = hashlib.sha256(content).hexdigest()
            if actual_sha != stored_sha:
                invalid_sha += 1
            else:
                verified_shas_on_disk[target_file.name] = actual_sha

        # 4. Проверка на сиротские файлы (Orphan Evidence)
        all_disk_files = [f for f in ACTS_DIR.glob("*") if f.is_file()]
        orphan_evidence = len(all_disk_files) - len(verified_shas_on_disk)
        orphan_evidence = max(0, orphan_evidence)

        # Оценка целостности закрытия
        closure_status = "PASS"
        if missing_artifacts > 0 or invalid_sha > 0:
            closure_status = "FAIL"
        elif crit_open > 0 or urg_open > 0 or high_open > 0:
            closure_status = "DEGRADED"

        fact_msg = (
            f"Реестр директив (Всего: {total_cnt}): Сгенерировано: {gen_cnt}, "
            f"Авторизовано: {auth_cnt}, В исполнении: {exec_cnt}, Закрыто: {ver_cnt}. "
            f"Открытых угроз: [CRITICAL: {crit_open}, URGENT: {urg_open}, HIGH: {high_open}]. "
            f"Аудит закрытия: Missing: {missing_artifacts}, Invalid SHA: {invalid_sha}, Orphan: {orphan_evidence}."
        )

        cause = "Штатный контроль жизненного цикла предписаний" if closure_status == "PASS" else (
            "Обнаружены открытые директивы реагирования по деградированным секторам" if closure_status == "DEGRADED" else
            f"Нарушение целостности закрывающих доказательств: Missing={missing_artifacts}, Invalid={invalid_sha}"
        )

        risk = "Все угрозы закрыты с подтверждением" if closure_status == "PASS" else (
            "Требуется человеческая авторизация и подтверждение исполнения открытых предписаний" if closure_status == "DEGRADED" else
            "Критический риск фальсификации или утраты закрывающих артефактов"
        )

        next_step = "Поддерживать мониторинг" if closure_status == "PASS" else (
            "Провести авторизацию директив (av-control ack) и зафиксировать закрывающие акты" if closure_status == "DEGRADED" else
            "Немедленно восстановить целостность каталога evidence_acts"
        )

        raw_art = (
            f"TOTAL_DIRECTIVES: {total_cnt}\n"
            f"GENERATED: {gen_cnt}\n"
            f"AUTHORIZED: {auth_cnt}\n"
            f"EXECUTED_PENDING: {exec_cnt}\n"
            f"VERIFIED: {ver_cnt}\n"
            f"EVIDENCE_CLOSURE: {'PASS' if (missing_artifacts == 0 and invalid_sha == 0) else 'FAIL'}\n"
            f"MISSING_ARTIFACTS: {missing_artifacts}\n"
            f"INVALID_SHA: {invalid_sha}\n"
            f"ORPHAN_EVIDENCE: {orphan_evidence}\n"
            f"CRITICAL_OPEN: {crit_open}\n"
            f"URGENT_OPEN: {urg_open}\n"
            f"HIGH_OPEN: {high_open}"
        )

        return self.engine.evaluate(
            node_type="LOCAL",
            status=closure_status,
            fact=fact_msg,
            cause=cause,
            risk=risk,
            next_step=next_step,
            expected_result="100% подтверждение хешей закрытых директив, нулевые расхождения артефактов",
            raw_evidence=raw_art,
            proof_level="CYCLE"
        )

if __name__ == "__main__":
    guard = EnforcementGuard()
    res = guard.inspect_and_audit()
    print(res["report_text"])
