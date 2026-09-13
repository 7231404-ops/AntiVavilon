import sys
import json
import inspect
import sqlite3
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from evidence_gate_engine import EvidenceGateEngine

WORKDIR = Path.home() / "AntiVavilon"
MUSTANG_DB = WORKDIR / "data" / "mustang_depot.db"
AV_DB = WORKDIR / "antivavilon.db"
DIRECTIVE_DIR = WORKDIR / "reports" / "directives"
DIRECTIVE_DIR.mkdir(parents=True, exist_ok=True)

class A18EnforceEngine:
    def __init__(self):
        self._verify_api_compatibility()
        self.engine = EvidenceGateEngine()

    def _verify_api_compatibility(self):
        sig = inspect.signature(EvidenceGateEngine.evaluate)
        params = sig.parameters.keys()
        if "proof_level" not in params:
            raise RuntimeError("API MISMATCH: EvidenceGateEngine.evaluate() не поддерживает параметр 'proof_level'.")

    def generate_directives(self) -> dict:
        if not MUSTANG_DB.exists():
            return {"status": "FAIL", "message": f"База {MUSTANG_DB} не найдена"}

        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        date_code = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        directives = []

        with sqlite3.connect(MUSTANG_DB) as conn:
            cursor = conn.cursor()

            # 1. CBDC
            cursor.execute("""
                SELECT contract_id, recipient_depot, allocated_cbdc_kzt_m, spent_cbdc_kzt_m, telemetry_match_pct, blocked_leakage_kzt_m
                FROM digital_tenge_fuel_contracts
                WHERE telemetry_match_pct < 95.0 OR spent_cbdc_kzt_m > allocated_cbdc_kzt_m;
            """)
            for row in cursor.fetchall():
                d_id = f"DIR-CBDC-{date_code}-{row[0][:8]}"
                directives.append({
                    "id": d_id,
                    "sector": "CBDC / ДЕПО",
                    "target": f"Контракт {row[0]} ({row[1]})",
                    "risk": f"Сверка телеметрии {row[4]}% (<95%). Заблокировано утечек: {row[5]:.1f} млн ₸",
                    "action": "ПРИОСТАНОВИТЬ СМАРТ-СПИСАНИЯ. Провести поверку одометров и расходомеров депо в 24ч.",
                    "priority": "CRITICAL"
                })

            # 2. AGRO
            cursor.execute("""
                SELECT t.field_id, f.region, f.crop_type, t.soil_moisture_pct, t.water_deficit_pct, t.ndvi_index
                FROM agro_water_telemetry t
                JOIN agro_fields f ON t.field_id = f.field_id
                WHERE t.water_deficit_pct > 35.0 OR t.soil_moisture_pct < 12.0;
            """)
            for row in cursor.fetchall():
                d_id = f"DIR-AGRO-{date_code}-{row[0]}"
                directives.append({
                    "id": d_id,
                    "sector": "АГРО-КОНТУР",
                    "target": f"Поле {row[0]} ({row[1]}, {row[2]})",
                    "risk": f"Дефицит влаги {row[4]}%, влажность {row[3]}%, NDVI {row[5]}",
                    "action": "АКТИВИРОВАТЬ ТОЧЕЧНОЕ ОРОШЕНИЕ. Внести нормы влагонакопления согласно регламенту A18.",
                    "priority": "HIGH"
                })

            # 3. ENERGY
            cursor.execute("""
                SELECT station_id, facility_name, region, wear_and_tear_pct, vibration_velocity_mms, failure_probability_pct
                FROM chp_heating_telemetry
                WHERE failure_probability_pct > 25.0 OR wear_and_tear_pct > 70.0 OR vibration_velocity_mms > 7.1;
            """)
            for row in cursor.fetchall():
                d_id = f"DIR-NRG-{date_code}-{row[0]}"
                directives.append({
                    "id": d_id,
                    "sector": "ЭНЕРГЕТИКА / ТЭЦ",
                    "target": f"{row[1]} ({row[2]}, ID: {row[0]})",
                    "risk": f"Износ {row[3]}%, виброскорость {row[4]} мм/с, вероятность аварии {row[5]}%",
                    "action": "ПРОВЕСТИ ДИНАМИЧЕСКУЮ БАЛАНСИРОВКУ ТУРБИН. Снизить пиковую нагрузку, направить бригаду ТО.",
                    "priority": "URGENT"
                })

            # 4. CBAM
            cursor.execute("""
                SELECT lot_id, producer, metal_type, volume_tons, specific_emissions_tco2_per_ton, eu_benchmark_tco2_per_ton
                FROM cbam_metallurgy_registry
                WHERE specific_emissions_tco2_per_ton > eu_benchmark_tco2_per_ton;
            """)
            for row in cursor.fetchall():
                d_id = f"DIR-CBAM-{date_code}-{row[0]}"
                directives.append({
                    "id": d_id,
                    "sector": "CBAM / МЕТАЛЛУРГИЯ",
                    "target": f"Партия {row[0]} ({row[1]}, {row[2]} {row[3]:,.0f} т)",
                    "risk": f"Эмиссия {row[4]} tCO₂/т превышает бенчмарк ЕС ({row[5]} tCO₂/т)",
                    "action": "ЗАПУСТИТЬ ПАКЕТ ДЕКАРБОНИЗАЦИИ SCOPE 1/2. Заблокировать экспорт до оформления сертификатов.",
                    "priority": "HIGH"
                })

        with sqlite3.connect(AV_DB) as a_conn:
            inserted_cnt = 0
            for d in directives:
                raw_token = f"{d['id']}|{now_utc}|{d['sector']}|{d['target']}|{d['action']}"
                d_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
                cur = a_conn.cursor()
                cur.execute("""
                    INSERT OR IGNORE INTO enforcement_directives 
                    (directive_id, created_utc, sector, priority, target_entity, threat_payload, mandated_action, lifecycle_status, checksum_sha256)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'DIRECTIVE_GENERATED', ?);
                """, (d['id'], now_utc, d['sector'], d['priority'], d['target'], d['risk'], d['action'], d_hash))
                if cur.rowcount > 0:
                    inserted_cnt += 1
            a_conn.commit()

        out_file = DIRECTIVE_DIR / f"directives_{date_code}.log"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write("========================================================\n")
            f.write("       🛡️ A18 СУВЕРЕННЫЙ РЕЕСТР ДИРЕКТИВ // PENDING\n")
            f.write(f"       ВРЕМЯ ФИКСАЦИИ: {now_utc}\n")
            f.write(f"       СТАТУС ИСПОЛНЕНИЯ: DIRECTIVE_GENERATED (NOT VERIFIED)\n")
            f.write(f"       НОВЫХ ПРЕДПИСАНИЙ: {inserted_cnt} (ВСЕГО СГЕНЕРИРОВАНО: {len(directives)})\n")
            f.write("========================================================\n\n")
            for i, d in enumerate(directives, 1):
                f.write(f"[{i}] {d['id']} // ПРИОРИТЕТ: {d['priority']} // СТАТУС: DIRECTIVE_GENERATED\n")
                f.write(f"  СЕКТОР:    {d['sector']}\n")
                f.write(f"  ОБЪЕКТ:    {d['target']}\n")
                f.write(f"  УГРОЗА:    {d['risk']}\n")
                f.write(f"  ДЕЙСТВИЕ:  {d['action']}\n")
                f.write("-" * 56 + "\n")

        print(out_file.read_text(encoding="utf-8"))
        print(f"✅ Директивы сохранены в БД (новых: {inserted_cnt}) и артефакт: {out_file}")

        return self.engine.evaluate(
            node_type="LOCAL",
            status="PASS",
            fact=f"Сформировано {len(directives)} директив (Новых в БД: {inserted_cnt}, Статус: DIRECTIVE_GENERATED)",
            cause="Плановая трансляция аномалий в юридически значимые предписания",
            risk="Требуется авторизация и закрытие фактическим актом исполнения (POST_ACTION_EVIDENCE)",
            next_step="Авторизовать предписания через av-control ack <ID>",
            expected_result="Предписания внесены в базу antivavilon.db со статусом DIRECTIVE_GENERATED",
            raw_evidence=f"TOTAL: {len(directives)}\nINSERTED: {inserted_cnt}\nFILE: {out_file.name}",
            proof_level="CYCLE"
        )

    def acknowledge_directive(self, directive_id: str, operator_name: str) -> dict:
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        with sqlite3.connect(AV_DB) as conn:
            cur = conn.cursor()
            cur.execute("SELECT lifecycle_status FROM enforcement_directives WHERE directive_id = ?;", (directive_id,))
            row = cur.fetchone()
            if not row:
                return {"status": "FAIL", "msg": f"Директива {directive_id} не найдена в реестре."}
            
            curr_st = row[0]
            if curr_st != "DIRECTIVE_GENERATED":
                return {"status": "FAIL", "msg": f"Недопустимый переход: директива в статусе '{curr_st}', ожидался 'DIRECTIVE_GENERATED'."}

            cur.execute("""
                UPDATE enforcement_directives 
                SET lifecycle_status = 'AUTHORIZED', authorized_by = ?, authorized_utc = ?
                WHERE directive_id = ? AND lifecycle_status = 'DIRECTIVE_GENERATED';
            """, (operator_name, now_utc, directive_id))
            conn.commit()
            return {"status": "SUCCESS", "msg": f"Директива {directive_id} успешно АВТОРИЗОВАНА оператором {operator_name}."}

    def execute_directive(self, directive_id: str) -> dict:
        with sqlite3.connect(AV_DB) as conn:
            cur = conn.cursor()
            cur.execute("SELECT lifecycle_status FROM enforcement_directives WHERE directive_id = ?;", (directive_id,))
            row = cur.fetchone()
            if not row:
                return {"status": "FAIL", "msg": f"Директива {directive_id} не найдена."}
            
            curr_st = row[0]
            if curr_st != "AUTHORIZED":
                return {"status": "FAIL", "msg": f"Недопустимый переход: статус '{curr_st}'. Директива должна быть сначала AUTHORIZED."}

            cur.execute("""
                UPDATE enforcement_directives 
                SET lifecycle_status = 'EXECUTED_PENDING_EVIDENCE'
                WHERE directive_id = ? AND lifecycle_status = 'AUTHORIZED';
            """, (directive_id,))
            conn.commit()
            return {"status": "SUCCESS", "msg": f"Директива {directive_id} переведена в EXECUTED_PENDING_EVIDENCE (Ожидание подтверждающего артефакта)."}

    def resolve_directive(self, directive_id: str, evidence_file_path: str) -> dict:
        p = Path(evidence_file_path).expanduser()
        if not p.exists() or not p.is_file():
            return {"status": "FAIL", "msg": f"Артефакт доказательства не найден на диске: {p}"}
        
        content = p.read_bytes()
        if len(content) == 0:
            return {"status": "FAIL", "msg": f"Артефакт доказательства пуст: {p}"}

        calc_sha = hashlib.sha256(content).hexdigest()
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        with sqlite3.connect(AV_DB) as conn:
            cur = conn.cursor()
            cur.execute("SELECT lifecycle_status, authorized_by FROM enforcement_directives WHERE directive_id = ?;", (directive_id,))
            row = cur.fetchone()
            if not row:
                return {"status": "FAIL", "msg": f"Директива {directive_id} не найдена."}

            curr_st, auth_by = row
            if curr_st != "EXECUTED_PENDING_EVIDENCE":
                return {
                    "status": "FAIL", 
                    "msg": f"Строгий переход нарушен: директива в статусе '{curr_st}'. Закрытие разрешено ТОЛЬКО из статуса 'EXECUTED_PENDING_EVIDENCE'."
                }

            cur.execute("""
                UPDATE enforcement_directives 
                SET lifecycle_status = 'VERIFIED', post_evidence_sha = ?, closed_utc = ?
                WHERE directive_id = ? AND lifecycle_status = 'EXECUTED_PENDING_EVIDENCE';
            """, (calc_sha, now_utc, directive_id))
            conn.commit()

            return {
                "status": "SUCCESS", 
                "msg": f"Директива {directive_id} переведена в VERIFIED. Артефакт: {p.name}, SHA256: {calc_sha[:16]}..."
            }

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "generate"
    engine = A18EnforceEngine()

    if action == "generate":
        engine.generate_directives()
    elif action == "ack" and len(sys.argv) > 2:
        d_id = sys.argv[2]
        op = sys.argv[3] if len(sys.argv) > 3 else "СЕРГЕЙ ПЕТРОВИЧ"
        res = engine.acknowledge_directive(d_id, op)
        print(f"[{res['status']}] {res['msg']}")
    elif action == "execute" and len(sys.argv) > 2:
        d_id = sys.argv[2]
        res = engine.execute_directive(d_id)
        print(f"[{res['status']}] {res['msg']}")
    elif action == "resolve" and len(sys.argv) > 3:
        d_id = sys.argv[2]
        file_path = sys.argv[3]
        res = engine.resolve_directive(d_id, file_path)
        print(f"[{res['status']}] {res['msg']}")
    elif action == "list":
        with sqlite3.connect(AV_DB) as conn:
            rows = conn.execute("SELECT directive_id, sector, priority, lifecycle_status, authorized_by, post_evidence_sha FROM enforcement_directives ORDER BY created_utc DESC LIMIT 15;").fetchall()
            print("\n📋 РЕЕСТР ДИРЕКТИВ И СТАТУСЫ ИСПОЛНЕНИЯ (LIFECYCLE):")
            print("-" * 90)
            for r in rows:
                sha_str = f"SHA: {r[5][:12]}..." if r[5] else "SHA: -"
                print(f"• {r[0]} | {r[1]} | {r[2]} | СТАТУС: {r[3]} | АВТОР: {r[4] or '-'} | {sha_str}")
