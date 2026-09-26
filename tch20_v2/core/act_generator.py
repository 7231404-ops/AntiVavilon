import tempfile
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path

from .db import get_conn


class ActGenerationBlocked(Exception):
    pass


def _validate_trusted_gold(trusted_gold_result):
    if not isinstance(trusted_gold_result, dict):
        raise ActGenerationBlocked(
            "ACT BLOCKED: TrustedGold result отсутствует."
        )

    if trusted_gold_result.get("gold_status") != "TRUSTED_GOLD_ESTABLISHED":
        raise ActGenerationBlocked(
            "ACT BLOCKED: TrustedGold не подтверждён."
        )

    if trusted_gold_result.get("signature_verified") is not True:
        raise ActGenerationBlocked(
            "ACT BLOCKED: TrustedGold signature не подтверждён."
        )


def validate_act_preflight(order_id, trusted_gold_result):
    """
    Предварительная проверка условий ACT ДО физического перехода в PAID.

    Не меняет stage.
    Не пишет PAID.
    Не создаёт ACT.
    Не создаёт audit transition.

    Цель:
    исключить ситуацию, когда PAID уже закрыт,
    а ACT впоследствии блокируется из-за несоответствия
    TrustedGold и фактического Evidence.
    """
    _validate_trusted_gold(trusted_gold_result)

    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT
                o.stage,
                e.rrn_or_hash,
                p.provenance_ref
            FROM orders o
            JOIN evidence_records e
                ON e.order_id = o.order_id
            JOIN provenance_records p
                ON p.order_id = o.order_id
            WHERE o.order_id = ?
            """,
            (str(order_id),),
        ).fetchone()

        if not row:
            raise ActGenerationBlocked(
                "ACT PREFLIGHT BLOCKED: требуется Evidence + Provenance."
            )

        if row["stage"] != "PROVENANCE_VERIFIED":
            raise ActGenerationBlocked(
                "ACT PREFLIGHT BLOCKED: требуется "
                "PROVENANCE_VERIFIED до PAID."
            )

        txid = trusted_gold_result.get("transaction_id")

        if txid and row["rrn_or_hash"] != str(txid):
            raise ActGenerationBlocked(
                "ACT PREFLIGHT BLOCKED: TrustedGold transaction_id "
                "не совпадает с Evidence."
            )


def generate_signed_act(order_id, trusted_gold_result):
    """
    ACT Generator v2.

    Предусловия:
        - Evidence существует
        - Provenance существует
        - order.stage == PAID
        - существует физический PAID closure
        - TrustedGold подтверждён вызывающей стороной

    ACT Generator:
        - НЕ меняет stage
        - НЕ устанавливает PAID
        - НЕ устанавливает GOLD
        - НЕ создаёт audit transition
        - создаёт ACT-файл
        - создаёт SHA256 sidecar
        - регистрирует ACT в closing_acts
    """

    _validate_trusted_gold(trusted_gold_result)

    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT
                o.order_id,
                o.client_id,
                o.service_code,
                o.amount_kzt,
                o.stage,
                o.evidence_ref,
                e.verified_at AS evidence_verified_at,
                e.verifier AS evidence_verifier,
                p.provenance_type,
                p.provenance_ref,
                p.verified_at AS provenance_verified_at,
                p.verifier AS provenance_verifier
            FROM orders o
            JOIN evidence_records e
                ON e.order_id = o.order_id
            JOIN provenance_records p
                ON p.order_id = o.order_id
            WHERE o.order_id = ?
              AND o.stage = 'PAID'
            """,
            (str(order_id),),
        ).fetchone()

        if not row:
            raise ActGenerationBlocked(
                "ACT BLOCKED: требуется PAID + Evidence + Provenance."
            )

        closure = conn.execute(
            """
            SELECT actor, timestamp
            FROM audit_log
            WHERE order_id = ?
              AND old_stage = 'PROVENANCE_VERIFIED'
              AND new_stage = 'PAID'
            ORDER BY id DESC
            LIMIT 1
            """,
            (str(order_id),),
        ).fetchone()

        if not closure:
            raise ActGenerationBlocked(
                "ACT BLOCKED: переход PROVENANCE_VERIFIED -> PAID "
                "не найден в audit trail."
            )

        # TrustedGold result должен соответствовать фактической оплате.
        txid = trusted_gold_result.get("transaction_id")
        if txid:
            evidence_tx = conn.execute(
                """
                SELECT rrn_or_hash
                FROM evidence_records
                WHERE order_id = ?
                ORDER BY id DESC
                LIMIT 1
                """,
                (str(order_id),),
            ).fetchone()

            if evidence_tx and str(evidence_tx["rrn_or_hash"]) != str(txid):
                raise ActGenerationBlocked(
                    "ACT BLOCKED: TrustedGold transaction_id "
                    "не совпадает с Evidence."
                )

        now = datetime.now()
        deadline = now + timedelta(days=1)

        digest = hashlib.sha256(
            (
                f"{row['order_id']}:"
                f"{row['evidence_ref']}:"
                f"{row['amount_kzt']}:"
                f"{row['provenance_ref']}:"
                f"{closure['timestamp']}:"
                f"{trusted_gold_result.get('trusted_payload_hash', '')}"
            ).encode("utf-8")
        ).hexdigest().upper()

        short_hash = digest[:12]

        acts_dir = (
            Path(__file__).resolve().parent.parent / "acts"
        )
        acts_dir.mkdir(parents=True, exist_ok=True)

        path = acts_dir / (
            f"ACT_{row['order_id']}_{short_hash}.txt"
        )

        content = f"""================================================================================
АКТ ПРИЕМА-ПЕРЕДАЧИ ОБЯЗАТЕЛЬСТВ И ВНЕДРЕНИЯ ТЧ-20
Суверенный контур «АнтиВавилон» | ACT v2
================================================================================
Номер акта:      ACT-{row['order_id']}-{short_hash}
Дата выпуска:    {now:%d.%m.%Y %H:%M:%S}

ЗАКАЗЧИК:        {row['client_id']}
ОБЪЕКТ:          ТЧ-20 / ТУ-1 / ТУ-152
СЕРВИС:          {row['service_code']}

EVIDENCE GATE
Статус:          PAID
Сумма:           {row['amount_kzt']:.2f} KZT
RRN / HASH:      {row['evidence_ref']}
Валидатор:       {row['evidence_verifier']}
Верификация:     {row['evidence_verified_at']}

PROVENANCE GATE
Тип:             {row['provenance_type']}
Provenance ref:  {row['provenance_ref']}
Валидатор:       {row['provenance_verifier']}
Верификация:     {row['provenance_verified_at']}

PAYMENT CLOSURE
Закрыл:          {closure['actor']}
Закрытие:        {closure['timestamp']}
Основание:       PROVENANCE_VERIFIED -> PAID

TRUSTED GOLD
Статус:          {trusted_gold_result['gold_status']}
Транзакция:      {trusted_gold_result.get('transaction_id', '')}
Источник:        {trusted_gold_result.get('source', '')}
External ref:    {trusted_gold_result.get('external_reference', '')}
Валидатор:       {trusted_gold_result.get('verifier', '')}
Signature:       {trusted_gold_result.get('signature_verified')}
Payload hash:    {trusted_gold_result.get('trusted_payload_hash', '')}

СРОК
Инспекционный срез: {deadline:%d.%m.%Y} 12:00

ARCHITECTURE
TrustedGold -> PAID -> ACT

ACT Generator не устанавливает PAID и не создаёт GOLD transition.

ACT CONTENT SHA256:
см. отдельный sidecar-файл {path.name}.sha256
================================================================================
"""

        path.write_text(content, encoding="utf-8")

        content_hash = hashlib.sha256(
            path.read_bytes()
        ).hexdigest().upper()

        sidecar = path.with_suffix(".sha256")
        sidecar.write_text(
            f"{content_hash}  {path.name}\n",
            encoding="utf-8",
        )

        act_number = f"ACT-{row['order_id']}-{short_hash}"

        conn.execute(
            """
            INSERT OR REPLACE INTO closing_acts
                (act_number, order_id, amount_kzt, act_hash, file_path)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                act_number,
                str(order_id),
                float(row["amount_kzt"]),
                content_hash,
                str(path),
            ),
        )
        conn.commit()

        return path


__all__ = [
    "ActGenerationBlocked",
    "generate_signed_act",
]


def prepare_act_payload(order_id: str, trusted_gold_result: dict, tmp_dir: Path = None) -> dict:
    """
    Фаза 1 (PREPARE): Сборка реквизитов и генерация временного файла акта.
    Разрешена на стадии PROVENANCE_VERIFIED. Не проводит изменений в БД.
    """
    _validate_trusted_gold(trusted_gold_result)
    
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT 
                o.order_id,
                o.client_id,
                o.service_code,
                o.amount_kzt,
                o.stage,
                o.evidence_ref,
                e.verified_at AS evidence_verified_at,
                e.verifier AS evidence_verifier,
                p.provenance_type,
                p.provenance_ref,
                p.verified_at AS provenance_verified_at,
                p.verifier AS provenance_verifier
            FROM orders o
            JOIN evidence_records e ON e.order_id = o.order_id
            JOIN provenance_records p ON p.order_id = o.order_id
            WHERE o.order_id = ?
              AND o.stage IN ('PROVENANCE_VERIFIED', 'PAID')
            """,
            (str(order_id),),
        ).fetchone()

        if not row:
            raise ActGenerationBlocked(
                "ACT PREPARE BLOCKED: требуется PROVENANCE_VERIFIED или PAID + Evidence + Provenance."
            )

        act_number = f"ACT_{row['order_id']}_{hashlib.sha256(row['order_id'].encode()).hexdigest()[:12].upper()}"
        
        target_dir = Path(tmp_dir) if tmp_dir else Path(tempfile.gettempdir())
        target_dir.mkdir(parents=True, exist_ok=True)
        tmp_file_path = target_dir / f"{act_number}.txt"

        act_content = f"""=== CLOSING ACT {act_number} ===
Order ID: {row['order_id']}
Client ID: {row['client_id']}
Amount: {row['amount_kzt']} KZT
Evidence Ref: {row['evidence_ref']}
Provenance Ref: {row['provenance_ref']}
Status: PREPARED
"""
        
        tmp_file_path.write_text(act_content, encoding="utf-8")
        act_hash = hashlib.sha256(act_content.encode("utf-8")).hexdigest()

        return {
            "act_number": act_number,
            "order_id": row["order_id"],
            "amount_kzt": row["amount_kzt"],
            "act_hash": act_hash,
            "tmp_file_path": str(tmp_file_path),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
