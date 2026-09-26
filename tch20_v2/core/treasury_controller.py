"""
TCH-20 (v2) Treasury Controller.

Explicit transition authority:
PROVENANCE_VERIFIED + TRUSTED_GOLD -> PAID -> ACT_GENERATED
"""

from typing import Dict, Any
from pathlib import Path

from .db import get_conn
from .evidence_gate import StateMachine
from .trusted_gold_gate import establish_trusted_gold, TrustedGoldGateViolation
from .act_generator import (
    prepare_act_payload,
    generate_signed_act,
    validate_act_preflight,
    ActGenerationBlocked,
)


class TreasuryViolation(Exception):
    """Нарушение казначейского регламента."""
    pass


class TreasuryController:
    """
    Контроллер казначейства.
    Управляет переходом из верифицированного внешнего доказательства (PROVENANCE_VERIFIED)
    в финальное бухгалтерское состояние (PAID) и инициирует выпуск юридически значимого акта.
    """

    @staticmethod
    def settle_order(
        order_id: str,
        trusted_evidence_path: Path,
        verification_key: str,
        treasury_officer: str = "treasury_controller_v2",
    ) -> Dict[str, Any]:
        with get_conn() as conn:
            order = conn.execute(
                """
                SELECT order_id, client_id, service_code, amount_kzt, stage, evidence_ref
                FROM orders
                WHERE order_id = ?
                """,
                (order_id,),
            ).fetchone()

            if not order:
                raise TreasuryViolation(f"Заказ {order_id} не найден.")

            if order["stage"] != "PROVENANCE_VERIFIED":
                raise TreasuryViolation(
                    f"Казначейский перевод в PAID заблокирован: заказ в статусе '{order['stage']}', "
                    "требуется 'PROVENANCE_VERIFIED'."
                )

        # 1. Строгая криптографическая проверка через TrustedGoldGate
        try:
            gold_result = establish_trusted_gold(
                order_id=order_id,
                verification_key=verification_key,
                verifier=treasury_officer,
            )
        except TrustedGoldGateViolation as exc:
            raise TreasuryViolation(f"Отказ TrustedGoldGate: {exc}") from exc

        if gold_result.get("gold_status") != "TRUSTED_GOLD_ESTABLISHED":
            raise TreasuryViolation("Trusted Gold не установлен.")

        # 2. ACT preflight ДО физического перехода в PAID.
        #
        # Это исключает известные причины отказа ACT
        # до необратимого бухгалтерского закрытия.
        try:
            validate_act_preflight(
                order_id=order_id,
                trusted_gold_result=gold_result,
            )
        except ActGenerationBlocked as exc:
            raise TreasuryViolation(
                f"ACT preflight отказал до PAID: {exc}"
            ) from exc

        # 3. Phase 1: Подготовка юридически значимого акта ДО записи PAID (PREPARE_ACT_BEFORE_PAID)
        try:
            act_payload = prepare_act_payload(order_id, gold_result)
        except ActGenerationBlocked as exc:
            raise TreasuryViolation(
                f"Ошибка выпуска акта после подтверждения оплаты: {exc}"
            ) from exc

        # 4. Phase 2: Единственная физическая точка перехода в PAID
        try:
            paid_result = StateMachine.close_paid(
                order_id=order_id,
                verifier=treasury_officer,
                trusted_gold_result=gold_result,
            )
        except Exception as exc:
            raise TreasuryViolation(
                f"PAID Gate отказал: {exc}"
            ) from exc

        try:
            act_result = generate_signed_act(order_id, gold_result)
        except ActGenerationBlocked as exc:
            raise TreasuryViolation(
                f"Ошибка выпуска акта после подтверждения оплаты: {exc}"
            ) from exc

        return {
            "status": "SETTLED",
            "order_id": order_id,
            "stage": paid_result["stage"],
            "gold_status": gold_result["gold_status"],
            "act": act_result,
        }
