import json
import hashlib
from pathlib import Path

from .db import get_conn


class GoldGateBlocked(Exception):
    pass


APPROVED_INDEPENDENT_SOURCES = {
    "bank_api",
    "bank_statement",
    "bank_confirmation",
    "payment_processor",
}

SYNTHETIC_MARKERS = {
    "synthetic",
    "fixture",
    "mock",
    "fake",
    "dummy",
    "test_fixture",
    "not real",
}


def _canonical_hash(payload: dict) -> str:
    hash_payload = dict(payload)
    hash_payload.pop("provenance_hash", None)

    canonical = json.dumps(
        hash_payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(canonical).hexdigest().upper()


def verify_gold(order_id: str, verifier: str) -> dict:
    base_dir = Path(__file__).resolve().parent.parent
    ev_dir = base_dir / "evidence"

    with get_conn() as conn:

        order = conn.execute(
            """
            SELECT order_id, amount_kzt, stage, evidence_ref
            FROM orders
            WHERE order_id=?
            """,
            (order_id,),
        ).fetchone()

        if not order:
            raise GoldGateBlocked(
                f"GOLD BLOCKED: заказ {order_id} не найден."
            )

        if order["stage"] != "PAID":
            raise GoldGateBlocked(
                f"GOLD BLOCKED: stage={order['stage']}, требуется PAID."
            )

        evidence = conn.execute(
            """
            SELECT id, rrn_or_hash, verifier, amount_kzt, verified_at
            FROM evidence_records
            WHERE order_id=?
            ORDER BY id DESC
            LIMIT 1
            """,
            (order_id,),
        ).fetchone()

        if not evidence:
            raise GoldGateBlocked(
                "GOLD BLOCKED: Evidence отсутствует."
            )

        provenance = conn.execute(
            """
            SELECT
                id,
                evidence_id,
                provenance_type,
                provenance_ref,
                verifier,
                verified_at
            FROM provenance_records
            WHERE order_id=?
            ORDER BY id DESC
            LIMIT 1
            """,
            (order_id,),
        ).fetchone()

        if not provenance:
            raise GoldGateBlocked(
                "GOLD BLOCKED: Provenance отсутствует."
            )

        # Evidence <-> Provenance
        if provenance["evidence_id"] != evidence["id"]:
            raise GoldGateBlocked(
                "GOLD BLOCKED: evidence_id в Provenance "
                "не совпадает с Evidence."
            )

        # Order <-> Evidence
        if order["evidence_ref"] != evidence["rrn_or_hash"]:
            raise GoldGateBlocked(
                "GOLD BLOCKED: evidence_ref заказа "
                "не совпадает с rrn_or_hash Evidence."
            )

        # Amount consistency
        if abs(
            float(order["amount_kzt"])
            - float(evidence["amount_kzt"])
        ) > 0.001:
            raise GoldGateBlocked(
                "GOLD BLOCKED: сумма заказа "
                "не совпадает с суммой Evidence."
            )

        source = str(
            provenance["provenance_type"]
        ).strip().lower()

        if source not in APPROVED_INDEPENDENT_SOURCES:
            raise GoldGateBlocked(
                f"GOLD BLOCKED: источник '{source}' "
                "не входит в список независимых источников."
            )

        # ВАЖНО:
        # ingress_adapter создаёт именно этот файл.
        prov_file = (
            ev_dir
            / f"{order_id}_ingress_provenance.json"
        )

        if not prov_file.is_file():
            raise GoldGateBlocked(
                "GOLD BLOCKED: физический артефакт "
                f"не найден: {prov_file}"
            )

        try:
            raw_data = json.loads(
                prov_file.read_text(encoding="utf-8")
            )
        except Exception as exc:
            raise GoldGateBlocked(
                f"GOLD BLOCKED: поврежден JSON артефакта: {exc}"
            )

        # Проверяем обязательные поля физического артефакта.
        required = {
            "order_id",
            "amount_kzt",
            "transaction_id",
            "source",
            "provenance_hash",
        }

        missing = required - set(raw_data)

        if missing:
            raise GoldGateBlocked(
                "GOLD BLOCKED: в физическом артефакте "
                f"отсутствуют поля: {', '.join(sorted(missing))}"
            )

        # Сверка физического payload с реестром.
        if str(raw_data["order_id"]) != str(order["order_id"]):
            raise GoldGateBlocked(
                "GOLD BLOCKED: order_id физического артефакта "
                "не совпадает с заказом."
            )

        if abs(
            float(raw_data["amount_kzt"])
            - float(order["amount_kzt"])
        ) > 0.001:
            raise GoldGateBlocked(
                "GOLD BLOCKED: сумма физического артефакта "
                "не совпадает с заказом."
            )

        if str(raw_data["transaction_id"]) != str(
            evidence["rrn_or_hash"]
        ):
            raise GoldGateBlocked(
                "GOLD BLOCKED: transaction_id физического "
                "артефакта не совпадает с Evidence."
            )

        if str(raw_data["source"]).strip().lower() != source:
            raise GoldGateBlocked(
                "GOLD BLOCKED: source физического артефакта "
                "не совпадает с Provenance."
            )

        # Криптографическая сверка.
        calculated_hash = _canonical_hash(raw_data)

        if calculated_hash != str(
            provenance["provenance_ref"]
        ).upper():
            raise GoldGateBlocked(
                "GOLD BLOCKED: canonical hash физического "
                "артефакта не совпадает с provenance_ref."
            )

        # Проверка synthetic markers.
        raw_text = json.dumps(
            raw_data,
            ensure_ascii=False,
            sort_keys=True,
        ).lower()

        for marker in SYNTHETIC_MARKERS:
            if marker in raw_text:
                raise GoldGateBlocked(
                    "GOLD BLOCKED: обнаружен синтетический "
                    f"маркер '{marker}'."
                )

        # GOLD — только audit event.
        # orders.stage остаётся PAID.
        conn.execute(
            """
            INSERT INTO audit_log(
                order_id,
                old_stage,
                new_stage,
                actor,
                reason
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                order_id,
                "PAID",
                "GOLD_ESTABLISHED",
                verifier,
                (
                    "GOLD Gate v2: физический артефакт, "
                    "Evidence, Provenance и canonical hash "
                    f"согласованы. Source={source}; "
                    f"Ref={provenance['provenance_ref']}"
                ),
            ),
        )

        conn.commit()

    return {
        "order_id": order_id,
        "gold_status": "ESTABLISHED",
        "source": source,
        "provenance_ref": provenance["provenance_ref"],
        "verifier": verifier,
    }
