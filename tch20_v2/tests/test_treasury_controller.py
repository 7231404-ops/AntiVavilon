import pytest
from pathlib import Path
from unittest.mock import patch

from core.treasury_controller import TreasuryController, TreasuryViolation


def test_treasury_blocks_invalid_initial_stage():
    """Казначейство не переводит в PAID заказ со статусом INVOICE_ISSUED."""
    with patch("core.treasury_controller.get_conn") as mock_conn:
        mock_order = {
            "order_id": "ORD-TEST-1",
            "stage": "INVOICE_ISSUED",
            "amount_kzt": 50000,
        }
        mock_cursor = mock_conn.return_value.__enter__.return_value
        mock_cursor.execute.return_value.fetchone.return_value = mock_order

        with pytest.raises(TreasuryViolation, match="требуется 'PROVENANCE_VERIFIED'"):
            TreasuryController.settle_order(
                order_id="ORD-TEST-1",
                trusted_evidence_path=Path("/dev/null"),
                verification_key="DUMMY",
            )


def test_treasury_blocks_on_gold_violation():
    """Казначейство блокирует PAID при непрохождении Trusted Gold."""
    with patch("core.treasury_controller.get_conn") as mock_conn, \
         patch("core.treasury_controller.establish_trusted_gold") as mock_gold:

        mock_order = {
            "order_id": "ORD-TEST-2",
            "stage": "PROVENANCE_VERIFIED",
            "amount_kzt": 50000,
        }
        mock_cursor = mock_conn.return_value.__enter__.return_value
        mock_cursor.execute.return_value.fetchone.return_value = mock_order

        from core.trusted_gold_gate import TrustedGoldGateViolation
        mock_gold.side_effect = TrustedGoldGateViolation("INVALID_SIGNATURE")

        with pytest.raises(TreasuryViolation, match="Отказ TrustedGoldGate: INVALID_SIGNATURE"):
            TreasuryController.settle_order(
                order_id="ORD-TEST-2",
                trusted_evidence_path=Path("/dev/null"),
                verification_key="DUMMY",
            )

def test_treasury_settle_success():
    """Казначейство переводит в PAID и генерирует акт при наличии Trusted Gold."""
    with patch("core.treasury_controller.get_conn") as mock_conn, \
         patch("core.treasury_controller.establish_trusted_gold") as mock_gold, \
         patch("core.treasury_controller.generate_signed_act") as mock_act, \
         patch("core.treasury_controller.prepare_act_payload") as mock_prep_act, \
            patch("core.treasury_controller.validate_act_preflight") as mock_preflight, \
         patch("core.treasury_controller.StateMachine._audit") as mock_audit, \
         patch("core.treasury_controller.StateMachine.close_paid") as mock_close_paid:

        mock_order = {
            "order_id": "ORD-TEST-OK",
            "stage": "PROVENANCE_VERIFIED",
            "amount_kzt": 100000,
            "client_id": "CLIENT-1",
            "service_code": "SVC-TCH20",
            "evidence_ref": "REF-123"
        }
        mock_cursor = mock_conn.return_value.__enter__.return_value
        mock_cursor.execute.return_value.fetchone.return_value = mock_order

        mock_gold.return_value = {
            "gold_status": "TRUSTED_GOLD_ESTABLISHED",
            "transaction_id": "TX-999888",
                "signature_verified": True
        }
        mock_act.return_value = {
            "act_number": "ACT-2026-001",
            "sha256": "FEDCBA0987654321"
        }

        mock_close_paid.return_value = {
            "order_id": "ORD-TEST-OK",
            "stage": "PAID",
        }

        res = TreasuryController.settle_order(
            order_id="ORD-TEST-OK",
            trusted_evidence_path=Path("/dev/null"),
            verification_key="REAL_KEY",
            treasury_officer="chief_accountant"
        )

        assert res["status"] == "SETTLED"
        assert res["stage"] == "PAID"
        assert res["gold_status"] == "TRUSTED_GOLD_ESTABLISHED"
        assert res["act"]["act_number"] == "ACT-2026-001"

        mock_close_paid.assert_called_once_with(
            order_id="ORD-TEST-OK",
            verifier="chief_accountant",
            trusted_gold_result=mock_gold.return_value,
        )
        mock_act.assert_called_once_with(
            "ORD-TEST-OK",
            mock_gold.return_value,
        )
