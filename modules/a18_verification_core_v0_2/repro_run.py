import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from modules.a18_verification_core_v0_2.core import (
    Claim,
    Evidence,
    VerificationCore,
)

content = sys.argv[1] if len(sys.argv) > 1 else "CTR=4.2%; leads=31"

evidence = Evidence(
    source="analytics",
    content=content,
    independent=True,
)

result = VerificationCore().verify(
    Claim("Реклама работает", evidence)
)

print(json.dumps({
    "status": result.status.value,
    "closed": result.closed,
    "evidence_hash": result.evidence_hash,
}, sort_keys=True))
