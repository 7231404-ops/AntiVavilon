#!/data/data/com.termux/files/usr/bin/bash
set -e

cd "$(dirname "$0")/../../../.."

EVIDENCE="modules/a18_rag_radar/evidence/production/A18_RAG_RADAR_PRODUCTION_EVIDENCE.json"
ORACLE="modules/a18_adapters/evaluator_v0_8.py"
APP="app.py"

echo "=============================================================="
echo "A18.OS RAG RADAR — PRODUCTION BASELINE"
echo "=============================================================="

echo
echo "[1] Python syntax"
python -m py_compile "$APP"
python -m py_compile "$ORACLE"
python -m py_compile evidence_integration_test.py
echo "PYTHON COMPILE: PASS"

echo
echo "[2] Evidence artifact"
test -f "$EVIDENCE"
echo "EVIDENCE FILE: PASS"

echo
echo "[3] Frozen ruleset"
python - <<'PY'
from modules.a18_adapters.evaluator_v0_8 import EvaluatorOracle

oracle = EvaluatorOracle()

EXPECTED = "7f3c7c7565af1c2a3ada1dc7d3f8bf081631319454435608defc84c87624af5f"

assert oracle.ruleset_hash == EXPECTED
assert len(oracle.rules) == 4

print("CORE:", "EvaluatorOracle v0.8")
print("MODE:", "REAL / FROZEN")
print("RULES:", len(oracle.rules))
print("RULESET SHA256:", oracle.ruleset_hash)
print("FROZEN RULESET: PASS")
PY

echo
echo "[4] Production evidence integrity"
python - <<'PY'
import json
import hashlib
from pathlib import Path

p = Path("modules/a18_rag_radar/evidence/production/A18_RAG_RADAR_PRODUCTION_EVIDENCE.json")

data = json.loads(p.read_text(encoding="utf-8"))

assert data["overall"] == "PASS"
assert data["health"] == "PASS"
assert data["ui_route"] == "PASS"
assert len(data["tests"]) == 3

expected = "845b467e02f7b6c7c0d3e52b641517dc3d65705547c7f418223a3deb609b82d8"

stored = data["evidence_manifest_sha256"]

payload = dict(data)
payload.pop("evidence_manifest_sha256", None)

canonical = json.dumps(
    payload,
    ensure_ascii=False,
    sort_keys=True,
    indent=2,
).encode("utf-8")

actual = hashlib.sha256(canonical).hexdigest()

print("STORED HASH :", stored)
print("CALCULATED  :", actual)

assert stored == actual
assert actual == expected

print("EVIDENCE INTEGRITY: PASS")
PY

echo
echo "[5] Full integration test"
python evidence_integration_test.py

echo
echo "=============================================================="
echo "A18.OS RAG RADAR — BASELINE: PASS"
echo "=============================================================="
