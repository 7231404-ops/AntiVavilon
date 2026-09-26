import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANAGE = ROOT / "manage.py"


def test_legacy_gold_cli_is_blocked():
    result = subprocess.run(
        [
            sys.executable,
            str(MANAGE),
            "gold",
            "TEST-ORDER",
            "TEST-VERIFIER",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 2

    assert "BLOCKED: direct GOLD command is disabled." in result.stdout

    assert (
        "GOLD may only be established through TreasuryController"
        in result.stdout
    )

    assert "OK: GOLD POLICY PASSED" not in result.stdout
