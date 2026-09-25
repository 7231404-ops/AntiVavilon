import hashlib
from datetime import datetime, timedelta
from pathlib import Path

from .db import get_conn


class ActGenerationBlocked(Exception):
    pass


def generate_signed_act(order_id):
    with get_conn() as conn:
        row = conn.execute("""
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
        """, (order_id,)).fetchone()

        if not row:
            raise ActGenerationBlocked(
                "ACT BLOCKED: требуется PAID + Evidence + Provenance."
            )

        closure = conn.execute("""
            SELECT actor, timestamp
            FROM audit_log
            WHERE order_id = ?
              AND old_stage = 'PROVENANCE_VERIFIED'
              AND new_stage = 'PAID'
            ORDER BY id DESC
            LIMIT 1
        """, (order_id,)).fetchone()

        if not closure:
            raise ActGenerationBlocked(
                "ACT BLOCKED: переход PROVENANCE_VERIFIED -> PAID "
                "не найден в audit trail."
            )

    gold = conn.execute("""
        SELECT actor, timestamp, reason
        FROM audit_log
        WHERE order_id = ?
          AND old_stage = 'PAID'
          AND new_stage = 'GOLD_ESTABLISHED'
        ORDER BY id DESC
        LIMIT 1
    """, (order_id,)).fetchone()

    if not gold:
        raise ActGenerationBlocked(
            "ACT BLOCKED: GOLD_ESTABLISHED не найден в audit trail."
        )

    now = datetime.now()
    deadline = now + timedelta(days=1)

    digest = hashlib.sha256(
        f"{row['order_id']}:{row['evidence_ref']}:"
        f"{row['amount_kzt']}:{row['provenance_ref']}:"
        f"{closure['timestamp']}"
        .encode()
    ).hexdigest().upper()

    short_hash = digest[:12]

    path = (
        Path(__file__).resolve().parent.parent
        / "acts"
        / f"ACT_{row['order_id']}_{short_hash}.txt"
    )

    gold_status = "ESTABLISHED"

    content = f"""================================================================================
АКТ ПРИЕМА-ПЕРЕДАЧИ ОБЯЗАТЕЛЬСТВ И ВНЕДРЕНИЯ ТЧ-20
Суверенный контур «АнтиВавилон» | v2
Номер акта:      ACT-{row['order_id']}-{short_hash}
Дата выпуска:    {now:%d.%m.%Y %H:%M:%S}
================================================================================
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

GOLD
Статус:          {gold_status}
Валидатор:       {gold['actor']}
Верификация:     {gold['timestamp']}
Основание:       {gold['reason']}

СРОК:
Инспекционный срез: {deadline:%d.%m.%Y} 12:00

GOLD SCOPE:
GOLD_ESTABLISHED означает согласованность локальной доказательной цепочки
Evidence + Provenance + canonical hash + audit trail.
Независимое подтверждение происхождения банковского документа
внешним доверенным источником не установлено.

ACT CONTENT SHA256:
см. отдельный sidecar-файл ACT_*.sha256
================================================================================
"""

    path.write_text(content, encoding="utf-8")
    
    # Регистрация в реестре актов closing_acts
    try:
        conn.execute("""
            INSERT OR REPLACE INTO closing_acts (act_number, order_id, amount_kzt, act_hash, file_path)
            VALUES (?, ?, ?, ?, ?)
        """, (f"ACT-{act_id}", order_id, float(row["amount_kzt"]), file_digest, str(path)))
        conn.commit()
    except Exception as exc:
        pass

    # SHA256 именно записанного ACT-файла.
    content_hash = hashlib.sha256(path.read_bytes()).hexdigest().upper()

    sidecar = path.with_suffix(".sha256")
    sidecar.write_text(
        f"{content_hash}  {path.name}\n",
        encoding="utf-8",
    )

    return path
