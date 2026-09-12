from enum import Enum
from dataclasses import dataclass, field
import hashlib
import json

class DecisionStatus(str, Enum):
    CLAIMED = "CLAIMED"
    EVIDENCE_ATTACHED = "EVIDENCE_ATTACHED"
    DECIDED = "DECIDED"
    ACTIONED = "ACTIONED"
    RESULT_RECORDED = "RESULT_RECORDED"
    VERIFIED = "VERIFIED"
    REPRODUCED = "REPRODUCED"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    UNVERIFIED = "UNVERIFIED"
    BLOCKED = "BLOCKED"

TERMINAL_STATES = {
    DecisionStatus.CONFIRMED,
    DecisionStatus.REJECTED,
    DecisionStatus.UNVERIFIED,
    DecisionStatus.BLOCKED
}

@dataclass
class Evidence:
    id: str
    source: str
    timestamp: str
    payload: dict
    sha256: str

    @staticmethod
    def compute_hash(payload: dict) -> str:
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

@dataclass
class Decision:
    id: str
    claim: str
    owner: str
    status: DecisionStatus = DecisionStatus.CLAIMED
    evidence: list = field(default_factory=list)
    decision_text: str = ""
    action_text: str = ""
    result: dict = None
    verification: dict = None
    reproduction: dict = None
    history: list = field(default_factory=list)

    def _assert_not_terminal(self):
        if self.status in TERMINAL_STATES:
            raise RuntimeError(f"BLOCKED: decision is in terminal state {self.status.value}; reopen() required")

    def attach_evidence(self, ev: Evidence):
        self._assert_not_terminal()
        if self.status != DecisionStatus.CLAIMED:
            raise RuntimeError("BLOCKED: evidence can only be attached to CLAIMED decision")
        self.evidence.append(ev)
        self.status = DecisionStatus.EVIDENCE_ATTACHED
        self.history.append(("attach_evidence", self.status.value))

    def decide(self, decision_text: str):
        self._assert_not_terminal()
        if self.status != DecisionStatus.EVIDENCE_ATTACHED:
            raise RuntimeError("BLOCKED: cannot decide without evidence attached")
        self.decision_text = decision_text
        self.status = DecisionStatus.DECIDED
        self.history.append(("decide", self.status.value))

    def act(self, action_text: str):
        self._assert_not_terminal()
        if self.status != DecisionStatus.DECIDED:
            raise RuntimeError("BLOCKED: cannot act without decision")
        self.action_text = action_text
        self.status = DecisionStatus.ACTIONED
        self.history.append(("act", self.status.value))

    def record_result(self, result: dict):
        self._assert_not_terminal()
        if self.status != DecisionStatus.ACTIONED:
            raise RuntimeError("BLOCKED: cannot record result without action")
        self.result = result
        self.status = DecisionStatus.RESULT_RECORDED
        self.history.append(("record_result", self.status.value))

    def verify(self, verification_payload: dict):
        self._assert_not_terminal()
        if self.status != DecisionStatus.RESULT_RECORDED:
            raise RuntimeError("PHYSICAL BAN: verification requires recorded result")
        self.verification = verification_payload
        self.status = DecisionStatus.VERIFIED
        self.history.append(("verify", self.status.value))

    def reproduce(self, reproduction_payload: dict):
        self._assert_not_terminal()
        if self.status != DecisionStatus.VERIFIED:
            raise RuntimeError("BLOCKED: cannot reproduce without verification")
        original_actor = self.owner
        reproduction_actor = reproduction_payload.get("actor")
        if reproduction_actor == original_actor:
            raise RuntimeError("BLOCKED: reproduction must be independent (different actor)")
        if "result_hash" not in reproduction_payload:
            raise RuntimeError("BLOCKED: reproduction payload must contain result_hash")
        original_result_hash = hashlib.sha256(json.dumps(self.result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        if reproduction_payload["result_hash"] != original_result_hash:
            raise RuntimeError("BLOCKED: reproduction result does not match original result hash")
        self.reproduction = reproduction_payload
        self.status = DecisionStatus.REPRODUCED
        self.history.append(("reproduce", self.status.value))

    def confirm(self):
        self._assert_not_terminal()
        if self.status != DecisionStatus.REPRODUCED:
            raise RuntimeError("BLOCKED: confirm requires REPRODUCED state")
        if not self.evidence:
            raise RuntimeError("BLOCKED: no evidence")
        if self.verification is None:
            raise RuntimeError("BLOCKED: no verification")
        if self.reproduction is None:
            raise RuntimeError("BLOCKED: no reproduction")
        self.status = DecisionStatus.CONFIRMED
        self.history.append(("confirm", self.status.value))

    def reopen(self, reason: str):
        if self.status not in TERMINAL_STATES:
            raise RuntimeError("BLOCKED: only terminal decisions can be reopened")
        self.status = DecisionStatus.CLAIMED
        self.history.append(("reopen", reason))
