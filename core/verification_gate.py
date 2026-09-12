from .decision_evidence import Decision, DecisionStatus

class VerificationGate:
    @staticmethod
    def has_result(decision: Decision) -> bool:
        return decision.result is not None and decision.status == DecisionStatus.RESULT_RECORDED

    @staticmethod
    def has_verification(decision: Decision) -> bool:
        return decision.verification is not None
