#!/usr/bin/env python3
"""
TCH-20 (v2) Bank Statement Batch Clearing CLI (Idempotent & Resilient).
Full Zero-Trust Pipeline:
  Parsed 1C -> EvidenceGate -> ProvenanceGate -> TreasuryController -> PAID.
"""

import sys
import os
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.bank_feed_parser import (
    parse_1c_statement,
    extract_incoming_payments,
    build_trusted_artifacts,
)
from core.db import get_conn
from core.evidence_gate import StateMachine, EvidenceGateViolation
from core.treasury_controller import TreasuryController, TreasuryViolation

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("treasury_clearing")


def get_order_stage(order_id: str) -> str:
    with get_conn() as conn:
        row = conn.execute("SELECT stage FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        if not row:
            raise TreasuryViolation(f"Заказ {order_id} отсутствует в реестре orders.")
        return row["stage"]


def main():
    if len(sys.argv) < 2:
        print("Использование: python3 scripts/process_bank_statement.py <файл_выписки.txt> [KEY]")
        sys.exit(1)

    statement_path = Path(sys.argv[1])
    if not statement_path.is_file():
        logger.error(f"Файл выписки не найден: {statement_path}")
        sys.exit(1)

    key = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("TCH20_VERIFICATION_KEY", "TCH20_TREASURY_MASTER_KEY_2026")

    logger.info(f"Разбор банковской выписки 1C: {statement_path}")
    docs = parse_1c_statement(statement_path)
    incoming = extract_incoming_payments(docs)
    logger.info(f"Целевых платежей к расчету: {len(incoming)}")

    evidence_dir = Path("evidence")
    success_count = 0
    fail_count = 0

    for payment in incoming:
        order_id = payment["order_id"]
        amount = payment["amount_kzt"]
        logger.info(f"=== Обработка {order_id} ({amount:.2f} KZT) ===")

        try:
            stage = get_order_stage(order_id)
        except TreasuryViolation as exc:
            logger.error(str(exc))
            fail_count += 1
            continue

        if stage == "PAID":
            logger.info(f"[{order_id}] Заказ уже полностью рассчитан (PAID). Пропуск.")
            success_count += 1
            continue

        # 1. Генерация подписанных Trusted Evidence & Provenance артефактов
        try:
            ev_file, prov_file = build_trusted_artifacts(payment, key, evidence_dir)
        except Exception as exc:
            logger.error(f"[{order_id}] Ошибка формирования артефактов: {exc}")
            fail_count += 1
            continue

        # 2. Stage: INVOICE_ISSUED -> PAYMENT_PENDING_VERIFICATION
        if stage == "INVOICE_ISSUED":
            try:
                claim_msg = f"Bank statement ref {payment['external_reference']}"
                StateMachine.claim_payment(order_id, claim_msg)
                stage = "PAYMENT_PENDING_VERIFICATION"
                logger.info(f"[{order_id}] -> PAYMENT_PENDING_VERIFICATION")
            except Exception as exc:
                logger.error(f"[{order_id}] Ошибка claim_payment: {exc}")
                fail_count += 1
                continue

        # 3. Stage: PAYMENT_PENDING_VERIFICATION -> LOCAL_EVIDENCE_VERIFIED
        if stage == "PAYMENT_PENDING_VERIFICATION":
            try:
                StateMachine.verify_and_close(order_id, str(ev_file), verifier="bank_feed_clearing")
                stage = "LOCAL_EVIDENCE_VERIFIED"
                logger.info(f"[{order_id}] EvidenceGate: OK -> LOCAL_EVIDENCE_VERIFIED")
            except EvidenceGateViolation as exc:
                logger.warning(f"[{order_id}] EvidenceGate отклонен: {exc}")
                fail_count += 1
                continue

        # 4. Stage: LOCAL_EVIDENCE_VERIFIED -> PROVENANCE_VERIFIED
        if stage == "LOCAL_EVIDENCE_VERIFIED":
            try:
                StateMachine.verify_provenance(order_id, str(prov_file), verifier="bank_feed_clearing")
                stage = "PROVENANCE_VERIFIED"
                logger.info(f"[{order_id}] ProvenanceGate: OK -> PROVENANCE_VERIFIED")
            except EvidenceGateViolation as exc:
                logger.warning(f"[{order_id}] ProvenanceGate отклонен: {exc}")
                fail_count += 1
                continue

        # 5. Stage: PROVENANCE_VERIFIED -> PAID (TreasuryController & Closing Act)
        if stage == "PROVENANCE_VERIFIED":
            try:
                result = TreasuryController.settle_order(
                    order_id=order_id,
                    trusted_evidence_path=ev_file,
                    verification_key=key,
                    treasury_officer="bank_feed_clearing"
                )
                act_val = result.get("act")
                act_name = getattr(act_val, "name", str(act_val))
                logger.info(f"[{order_id}] КАЗНАЧЕЙСКИЙ РАСЧЕТ УСПЕШЕН: stage=PAID, Act={act_name}")
                success_count += 1
            except TreasuryViolation as exc:
                logger.error(f"[{order_id}] Отказ казначейства: {exc}")
                fail_count += 1
            except Exception as exc:
                logger.error(f"[{order_id}] Критический сбой казначейства: {exc}")
                fail_count += 1

    logger.info(f"Итог клиринга: успешно {success_count}, отклонено {fail_count}")


if __name__ == "__main__":
    main()
