#!/usr/bin/env python3

from pathlib import Path
import ast
import json
import re
import subprocess
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "evidence" / "TCH20_AUTHORITY_CHAIN_AUDIT.json"

FILES = {
    "ingress": ROOT / "core" / "ingress_adapter.py",
    "treasury": ROOT / "core" / "treasury_controller.py",
    "evidence_gate": ROOT / "core" / "evidence_gate.py",
    "trusted_gold": ROOT / "core" / "trusted_gold_gate.py",
    "act_generator": ROOT / "core" / "act_generator.py",
    "payment_claim": ROOT / "core" / "payment_claim.py",
}

def read(name):
    return FILES[name].read_text(encoding="utf-8")

def functions_with_call(source, function_name):
    tree = ast.parse(source)
    hits = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for child in ast.walk(node):
                if isinstance(child, ast.Call):
                    fn = child.func
                    if isinstance(fn, ast.Attribute) and fn.attr == function_name:
                        hits.append(node.name)
                    elif isinstance(fn, ast.Name) and fn.id == function_name:
                        hits.append(node.name)

    return sorted(set(hits))

def imports_name(source, name):
    return bool(re.search(
        rf"\b(?:from\s+[.\w]+\s+import\s+[^#\n]*\b{name}\b|"
        rf"import\s+[.\w]*\b{name}\b)",
        source,
    ))

def run_tests():
    proc = subprocess.run(
        ["python3", "-m", "pytest", "-q"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    return {
        "returncode": proc.returncode,
        "passed": proc.returncode == 0,
        "stdout_tail": proc.stdout[-4000:],
        "stderr_tail": proc.stderr[-2000:],
    }

def main():
    evidence = {
        "report": "TCH20 Authority Chain Audit",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            text=True,
        ).strip(),
        "commit_subject": subprocess.check_output(
            ["git", "log", "-1", "--pretty=%s"],
            cwd=ROOT,
            text=True,
        ).strip(),
        "production_db_mutation": "NOT_PERFORMED",
        "checks": {},
    }

    ingress = read("ingress")
    treasury = read("treasury")
    evidence_gate = read("evidence_gate")
    act = read("act_generator")
    trusted = read("trusted_gold")
    payment_claim = read("payment_claim")

    # 1. Ingress authority boundary.
    ingress_paid_calls = functions_with_call(ingress, "close_paid")
    evidence["checks"]["ingress_does_not_close_paid"] = {
        "pass": not ingress_paid_calls,
        "calls": ingress_paid_calls,
    }

    # 2. Treasury owns runtime PAID transition.
    treasury_paid_calls = functions_with_call(treasury, "close_paid")
    evidence["checks"]["treasury_calls_close_paid"] = {
        "pass": treasury_paid_calls == ["settle_order"],
        "calls": treasury_paid_calls,
    }

    # 3. ACT generation authority.
    treasury_act_calls = functions_with_call(treasury, "generate_signed_act")
    evidence["checks"]["treasury_calls_generate_act"] = {
        "pass": treasury_act_calls == ["settle_order"],
        "calls": treasury_act_calls,
    }

    # 4. TrustedGold authority.
    treasury_gold_calls = functions_with_call(treasury, "establish_trusted_gold")
    evidence["checks"]["treasury_calls_trusted_gold"] = {
        "pass": treasury_gold_calls == ["settle_order"],
        "calls": treasury_gold_calls,
    }

    # 5. Evidence gate physically owns PAID writer.
    evidence_gate_tree = ast.parse(evidence_gate)
    close_paid_defs = [
        node.name
        for node in ast.walk(evidence_gate_tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == "close_paid"
    ]

    evidence["checks"]["evidence_gate_defines_close_paid"] = {
        "pass": "close_paid" in close_paid_defs,
        "functions": close_paid_defs,
    }

    # 6. Ingress explicitly contains the required boundary semantics.
    evidence["checks"]["ingress_boundary_markers"] = {
        "pass": (
            "PROVENANCE_VERIFIED" in ingress
            and "PAID" in ingress
            and "GOLD" in ingress
        ),
        "provenance_verified_present": "PROVENANCE_VERIFIED" in ingress,
        "paid_boundary_documented": "PAID" in ingress,
        "gold_boundary_documented": "GOLD" in ingress,
    }

    # 7. Treasury ordering.
    treasury_text = treasury
    positions = {
        "trusted_gold": treasury_text.find("establish_trusted_gold("),
        "act_preflight": treasury_text.find("validate_act_preflight("),
        "close_paid": treasury_text.find("StateMachine.close_paid("),
        "generate_act": treasury_text.find("generate_signed_act("),
    }

    evidence["checks"]["treasury_order"] = {
        "pass": (
            positions["trusted_gold"] >= 0
            and positions["act_preflight"] > positions["trusted_gold"]
            and positions["close_paid"] > positions["act_preflight"]
            and positions["generate_act"] > positions["close_paid"]
        ),
        "positions": positions,
        "required_order": [
            "TRUSTED_GOLD",
            "ACT_PREFLIGHT",
            "PAID",
            "ACT",
        ],
    }

    # 8. Legacy GOLD gate must not exist.
    source_files = list((ROOT / "core").glob("*.py"))
    legacy_hits = []

    for path in source_files:
        text = path.read_text(encoding="utf-8")
        if path.name == "gold_gate.py":
            legacy_hits.append(str(path.relative_to(ROOT)))
        if re.search(r"\bfrom\s+\.gold_gate\b|\bimport\s+.*gold_gate\b", text):
            legacy_hits.append(str(path.relative_to(ROOT)))

    evidence["checks"]["legacy_gold_gate_absent"] = {
        "pass": not legacy_hits,
        "hits": legacy_hits,
    }

    # 9. Direct CLI/runtime authority remains blocked by committed test.
    cli_test = ROOT / "tests" / "test_runtime_authority.py"
    evidence["checks"]["runtime_authority_test_present"] = {
        "pass": cli_test.exists(),
        "path": str(cli_test.relative_to(ROOT)),
    }

    # 10. Full suite.
    evidence["checks"]["full_test_suite"] = run_tests()

    failed = [
        name
        for name, result in evidence["checks"].items()
        if isinstance(result, dict) and result.get("pass") is False
    ]

    evidence["overall"] = "PASS" if not failed else "FAIL"
    evidence["failed_checks"] = failed

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(json.dumps({
        "overall": evidence["overall"],
        "commit": evidence["commit"],
        "failed_checks": failed,
        "report": str(OUT),
    }, ensure_ascii=False, indent=2))

    raise SystemExit(0 if evidence["overall"] == "PASS" else 1)

if __name__ == "__main__":
    main()
