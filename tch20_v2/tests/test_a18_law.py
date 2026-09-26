import unittest
import sys
from pathlib import Path

# Добавляем корень проекта в путь импорта
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.a18_law import (
    Stage,
    A18Violation,
    validate_transition,
    verify_evidence_package,
    require_closure_proof
)

class TestA18LawInvariants(unittest.TestCase):

    def test_valid_fsm_chain(self):
        """Проверка законного последовательного перехода по всему циклу"""
        chain = [
            (Stage.REQUEST, Stage.DECISION),
            (Stage.DECISION, Stage.TASK),
            (Stage.TASK, Stage.ACTION),
            (Stage.ACTION, Stage.EVIDENCE),
            (Stage.EVIDENCE, Stage.VERIFIED),
            (Stage.VERIFIED, Stage.CLOSED),
            (Stage.CLOSED, Stage.TRUSTED),
            (Stage.TRUSTED, Stage.REQUEST)
        ]
        for src, dst in chain:
            self.assertTrue(validate_transition(src, dst))

    def test_illegal_jump_forbidden(self):
        """Инвариант: перескок через стадии немедленно вызывает A18Violation"""
        with self.assertRaises(A18Violation) as ctx:
            validate_transition("REQUEST", "CLOSED")
        self.assertIn("CAUSALITY_VIOLATION", str(ctx.exception))

        with self.assertRaises(A18Violation) as ctx:
            validate_transition("ACTION", "VERIFIED")
        self.assertIn("CAUSALITY_VIOLATION", str(ctx.exception))

    def test_unknown_stage_rejected(self):
        """Инвариант: неизвестные произвольные статусы не допускаются"""
        with self.assertRaises(A18Violation):
            validate_transition("UNKNOWN_STATE", "TASK")

    def test_evidence_package_validation(self):
        """Инвариант: статус не подтверждается без хэша и PASS-гейта"""
        # Пустой evidence
        with self.assertRaises(A18Violation) as ctx:
            verify_evidence_package({})
        self.assertIn("MISSING_EVIDENCE", str(ctx.exception))

        # Нет хэша
        with self.assertRaises(A18Violation) as ctx:
            verify_evidence_package({"gate": "PASS"})
        self.assertIn("INVALID_EVIDENCE_HASH", str(ctx.exception))

        # Gate FAIL/REJECT
        with self.assertRaises(A18Violation) as ctx:
            verify_evidence_package({
                "gate": "FAIL",
                "evidence_hash": "b47c8f93a1d2e541098e94fa7216c5b9"
            })
        self.assertIn("GATE_REJECTED", str(ctx.exception))

        # Валидный evidence
        valid_ev = {
            "gate": "PASS",
            "evidence_hash": "b47c8f93a1d2e541098e94fa7216c5b9"
        }
        self.assertTrue(verify_evidence_package(valid_ev))

    def test_require_closure_proof_complete(self):
        """Инвариант: закрытие требует Evidence + Provenance + Cleared Gold"""
        evidence = {
            "gate": "PASS",
            "evidence_hash": "b47c8f93a1d2e541098e94fa7216c5b9"
        }
        provenance = {
            "source": "A18_B2B_CRM",
            "device_id": "SENSOR-DEPO-TCH20-01"
        }
        
        # 1. Полноценное закрытие
        gold_cleared = {"cleared": True, "amount": 140000}
        self.assertTrue(require_closure_proof(
            evidence=evidence,
            provenance=provenance,
            trusted_gold=gold_cleared
        ))

        # 2. Попытка закрыть с неподтвержденным клирингом
        gold_uncleared = {"cleared": False, "amount": 140000}
        with self.assertRaises(A18Violation) as ctx:
            require_closure_proof(
                evidence=evidence,
                provenance=provenance,
                trusted_gold=gold_uncleared
            )
        self.assertIn("UNCLEARED_TREASURY", str(ctx.exception))

if __name__ == "__main__":
    unittest.main()
