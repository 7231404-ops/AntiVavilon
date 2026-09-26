import hashlib
import json
from pathlib import Path

from .db import get_conn


class EvidenceGateViolation(Exception):
    pass


ALLOWED_SOURCES = {
    "kaspi",
    "bank",
    "bank_statement",
    "bank_statement_1c",
    "payment_receipt",
    "bank_api",
    "payment_processor",
}


class StateMachine:

    @staticmethod
    def _audit(conn, order_id, old_stage, new_stage, actor, reason):
        conn.execute(
            """
            INSERT INTO audit_log
            (order_id, old_stage, new_stage, actor, reason)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                order_id,
                old_stage,
                new_stage,
                actor,
                reason,
            ),
        )

    @staticmethod
    def create_order(order_id, client_id, service_code, amount_kzt):
        with get_conn() as conn:
            exists = conn.execute(
                "SELECT 1 FROM orders WHERE order_id=?",
                (order_id,),
            ).fetchone()

            if exists:
                raise EvidenceGateViolation(
                    f"Заказ {order_id} уже существует."
                )

            conn.execute(
                """
                INSERT INTO orders
                (order_id, client_id, service_code,
                 amount_kzt, stage)
                VALUES (?, ?, ?, ?, 'INVOICE_ISSUED')
                """,
                (
                    order_id,
                    client_id,
                    service_code,
                    float(amount_kzt),
                ),
            )

            StateMachine._audit(
                conn,
                order_id,
                None,
                "INVOICE_ISSUED",
                "system",
                "Заказ создан.",
            )

    @staticmethod
    def claim_payment(order_id, message):
        with get_conn() as conn:
            row = conn.execute(
                """
                SELECT stage
                FROM orders
                WHERE order_id=?
                """,
                (order_id,),
            ).fetchone()

            if not row:
                raise EvidenceGateViolation(
                    f"Заказ {order_id} не найден."
                )

            old_stage = row["stage"]

            if old_stage != "INVOICE_ISSUED":
                raise EvidenceGateViolation(
                    f"Нельзя заявить оплату из состояния "
                    f"{old_stage}."
                )

            conn.execute(
                """
                UPDATE orders
                SET stage='PAYMENT_PENDING_VERIFICATION',
                    updated_at=CURRENT_TIMESTAMP
                WHERE order_id=?
                """,
                (order_id,),
            )

            StateMachine._audit(
                conn,
                order_id,
                old_stage,
                "PAYMENT_PENDING_VERIFICATION",
                "client",
                str(message),
            )

    @staticmethod
    def verify_and_close(order_id, evidence_file, verifier):
        path = Path(evidence_file)

        if not path.is_file():
            raise EvidenceGateViolation(
                f"Evidence-файл не найден: {path}"
            )

        try:
            evidence = json.loads(
                path.read_text(encoding="utf-8")
            )
        except Exception as exc:
            raise EvidenceGateViolation(
                f"Evidence не является корректным JSON: {exc}"
            )

        required = {
            "order_id",
            "amount_kzt",
            "transaction_id",
            "source",
            "proof_hash",
        }

        missing = required - set(evidence.keys())

        if missing:
            raise EvidenceGateViolation(
                "Evidence отклонено: отсутствуют поля: "
                + ", ".join(sorted(missing))
            )

        if str(evidence["order_id"]) != order_id:
            raise EvidenceGateViolation(
                "Evidence отклонено: order_id не совпадает."
            )

        transaction_id = str(
            evidence["transaction_id"]
        ).strip()

        if not transaction_id:
            raise EvidenceGateViolation(
                "Evidence отклонено: transaction_id пуст."
            )

        source = str(
            evidence["source"]
        ).strip().lower()

        if source not in ALLOWED_SOURCES:
            raise EvidenceGateViolation(
                f"Evidence отклонено: неизвестный source={source}."
            )

        # proof_hash считается от всего Evidence,
        # кроме самого proof_hash.
        hash_payload = dict(evidence)
        hash_payload.pop("proof_hash", None)

        canonical = json.dumps(
            hash_payload,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")

        actual_hash = hashlib.sha256(
            canonical
        ).hexdigest().upper()

        supplied_hash = str(
            evidence["proof_hash"]
        ).strip().upper()

        if actual_hash != supplied_hash:
            raise EvidenceGateViolation(
                "Evidence отклонено: "
                "SHA256 proof_hash не совпадает."
            )

        amount = float(evidence["amount_kzt"])

        with get_conn() as conn:

            order = conn.execute(
                """
                SELECT order_id, amount_kzt, stage
                FROM orders
                WHERE order_id=?
                """,
                (order_id,),
            ).fetchone()

            if not order:
                raise EvidenceGateViolation(
                    f"Заказ {order_id} не найден."
                )

            if order["stage"] != "PAYMENT_PENDING_VERIFICATION":
                raise EvidenceGateViolation(
                    "Нельзя подтвердить оплату из состояния "
                    f"{order['stage']}."
                )

            expected = float(order["amount_kzt"])

            if abs(amount - expected) > 0.001:
                raise EvidenceGateViolation(
                    f"Evidence отклонено: сумма "
                    f"{amount:.2f} != ожидаемая "
                    f"{expected:.2f} KZT."
                )

            replay = conn.execute(
                """
                SELECT id, order_id
                FROM evidence_records
                WHERE rrn_or_hash=?
                """,
                (transaction_id,),
            ).fetchone()

            if replay:
                raise EvidenceGateViolation(
                    "Evidence отклонено: "
                    "transaction_id уже использован."
                )

            # -------------------------------------------------
            # LEVEL 1:
            # LOCAL_EVIDENCE_VERIFIED
            #
            # Это означает:
            # - JSON валиден
            # - order_id совпал
            # - сумма совпала
            # - SHA256 совпал
            # - transaction_id не использован
            #
            # Это НЕ означает подтверждение банком.
            # -------------------------------------------------

            cur = conn.execute(
                """
                INSERT INTO evidence_records
                (
                    order_id,
                    rrn_or_hash,
                    verifier,
                    evidence_type,
                    amount_kzt
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    transaction_id,
                    verifier,
                    "LOCAL_EVIDENCE",
                    amount,
                ),
            )

            evidence_id = cur.lastrowid

            conn.execute(
                """
                UPDATE orders
                SET stage='LOCAL_EVIDENCE_VERIFIED',
                    evidence_ref=?,
                    updated_at=CURRENT_TIMESTAMP
                WHERE order_id=?
                """,
                (
                    transaction_id,
                    order_id,
                ),
            )

            StateMachine._audit(
                conn,
                order_id,
                "PAYMENT_PENDING_VERIFICATION",
                "LOCAL_EVIDENCE_VERIFIED",
                verifier,
                (
                    "Evidence Gate: локальная "
                    "криптографическая и логическая "
                    "проверка пройдена. "
                    "Provenance банка НЕ подтверждён."
                ),
            )

            return {
                "order_id": order_id,
                "stage": "LOCAL_EVIDENCE_VERIFIED",
                "evidence_id": evidence_id,
                "transaction_id": transaction_id,
                "proof_hash": actual_hash,
            }

    @staticmethod
    def verify_provenance(order_id, provenance_file, verifier):
        """
        LEVEL 2.

        LOCAL_EVIDENCE_VERIFIED
            ->
        PROVENANCE_VERIFIED

        ВАЖНО:
        Этот Gate проверяет целостность и соответствие
        предоставленного provenance-документа.

        Наличие такого файла само по себе НЕ означает,
        что банк подтвердил транзакцию.
        Для реального GOLD потребуется независимый
        источник подтверждения.
        """

        path = Path(provenance_file)

        if not path.is_file():
            raise EvidenceGateViolation(
                f"Provenance-файл не найден: {path}"
            )

        try:
            provenance = json.loads(
                path.read_text(encoding="utf-8")
            )
        except Exception as exc:
            raise EvidenceGateViolation(
                f"Provenance не является корректным JSON: {exc}"
            )

        required = {
            "order_id",
            "amount_kzt",
            "transaction_id",
            "source",
            "provenance_hash",
        }

        missing = required - set(provenance.keys())

        if missing:
            raise EvidenceGateViolation(
                "Provenance отклонён: отсутствуют поля: "
                + ", ".join(sorted(missing))
            )

        if str(provenance["order_id"]) != order_id:
            raise EvidenceGateViolation(
                "Provenance отклонён: order_id не совпадает."
            )

        transaction_id = str(
            provenance["transaction_id"]
        ).strip()

        if not transaction_id:
            raise EvidenceGateViolation(
                "Provenance отклонён: transaction_id пуст."
            )

        # Хэш считается без самого provenance_hash.
        hash_payload = dict(provenance)
        hash_payload.pop("provenance_hash", None)

        canonical = json.dumps(
            hash_payload,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")

        actual_hash = hashlib.sha256(
            canonical
        ).hexdigest().upper()

        supplied_hash = str(
            provenance["provenance_hash"]
        ).strip().upper()

        if actual_hash != supplied_hash:
            raise EvidenceGateViolation(
                "Provenance отклонён: "
                "SHA256 provenance_hash не совпадает."
            )

        amount = float(provenance["amount_kzt"])

        with get_conn() as conn:

            order = conn.execute(
                """
                SELECT order_id, amount_kzt, stage
                FROM orders
                WHERE order_id=?
                """,
                (order_id,),
            ).fetchone()

            if not order:
                raise EvidenceGateViolation(
                    f"Заказ {order_id} не найден."
                )

            if order["stage"] != "LOCAL_EVIDENCE_VERIFIED":
                raise EvidenceGateViolation(
                    "Нельзя подтвердить provenance "
                    f"из состояния {order['stage']}."
                )

            expected_amount = float(order["amount_kzt"])

            if abs(amount - expected_amount) > 0.001:
                raise EvidenceGateViolation(
                    f"Provenance отклонён: сумма "
                    f"{amount:.2f} != ожидаемая "
                    f"{expected_amount:.2f} KZT."
                )

            evidence = conn.execute(
                """
                SELECT id, rrn_or_hash
                FROM evidence_records
                WHERE order_id=?
                ORDER BY id DESC
                LIMIT 1
                """,
                (order_id,),
            ).fetchone()

            if not evidence:
                raise EvidenceGateViolation(
                    "Provenance отклонён: "
                    "локальное Evidence отсутствует."
                )

            if transaction_id != evidence["rrn_or_hash"]:
                raise EvidenceGateViolation(
                    "Provenance отклонён: "
                    "transaction_id не совпадает "
                    "с локальным Evidence."
                )

            existing = conn.execute(
                """
                SELECT 1
                FROM provenance_records
                WHERE order_id=?
                """,
                (order_id,),
            ).fetchone()

            if existing:
                raise EvidenceGateViolation(
                    "Provenance для заказа уже подтверждён."
                )

            provenance_ref = actual_hash

            conn.execute(
                """
                INSERT INTO provenance_records
                (
                    order_id,
                    evidence_id,
                    provenance_type,
                    provenance_ref,
                    verifier
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    evidence["id"],
                    str(provenance["source"]),
                    provenance_ref,
                    verifier,
                ),
            )

            conn.execute(
                """
                UPDATE orders
                SET stage='PROVENANCE_VERIFIED',
                    updated_at=CURRENT_TIMESTAMP
                WHERE order_id=?
                """,
                (order_id,),
            )

            StateMachine._audit(
                conn,
                order_id,
                "LOCAL_EVIDENCE_VERIFIED",
                "PROVENANCE_VERIFIED",
                verifier,
                (
                    "Provenance Gate: документ прошёл "
                    "локальную проверку целостности, "
                    "суммы и связи с Evidence. "
                    "Это ещё НЕ GOLD."
                ),
            )

            return {
                "order_id": order_id,
                "stage": "PROVENANCE_VERIFIED",
                "provenance_ref": provenance_ref,
            }

    @staticmethod
    def close_paid(order_id, verifier, trusted_gold_result):
        """
        LEVEL 3 — единственная физическая точка перехода в PAID.

        Требует:
            PROVENANCE_VERIFIED
            +
            TRUSTED_GOLD_ESTABLISHED

        Только:
            PROVENANCE_VERIFIED -> PAID
        """

        if not isinstance(trusted_gold_result, dict):
            raise EvidenceGateViolation(
                "PAID запрещён: TrustedGold result отсутствует."
            )

        if trusted_gold_result.get("gold_status") != "TRUSTED_GOLD_ESTABLISHED":
            raise EvidenceGateViolation(
                "PAID запрещён: TrustedGold не подтверждён."
            )

        with get_conn() as conn:

            order = conn.execute(
                """
                SELECT order_id, stage
                FROM orders
                WHERE order_id=?
                """,
                (order_id,),
            ).fetchone()

            if not order:
                raise EvidenceGateViolation(
                    f"Заказ {order_id} не найден."
                )

            if order["stage"] != "PROVENANCE_VERIFIED":
                raise EvidenceGateViolation(
                    "PAID запрещён: текущий stage = "
                    f"{order['stage']}."
                )

            provenance = conn.execute(
                """
                SELECT id
                FROM provenance_records
                WHERE order_id=?
                """,
                (order_id,),
            ).fetchone()

            if not provenance:
                raise EvidenceGateViolation(
                    "PAID запрещён: provenance отсутствует."
                )

            conn.execute(
                """
                UPDATE orders
                SET stage='PAID',
                    updated_at=CURRENT_TIMESTAMP
                WHERE order_id=?
                """,
                (order_id,),
            )

            StateMachine._audit(
                conn,
                order_id,
                "PROVENANCE_VERIFIED",
                "PAID",
                verifier,
                (
                    "Оплата закрыта после "
                    "PROVENANCE_VERIFIED."
                ),
            )

            return {
                "order_id": order_id,
                "stage": "PAID",
            }
