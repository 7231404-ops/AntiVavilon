#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

cd ~/AntiVavilon

echo "======================================"
echo "A18 COMMERCIAL OS v1.1 HARDENING"
echo "======================================"

BASE="data/market_validation"
MOD="modules/a18_market_validation"
BACKUP="backups/commercial_os_v1_1"

mkdir -p "$BACKUP"

echo
echo "=== ENVIRONMENT ==="
echo "PWD: $(pwd)"
echo "Python: $(python3 --version)"
echo "Bash: $BASH_VERSION"

echo
echo "=== 1. MODULE CHECK ==="

for f in \
  "$MOD/commercial_chain.py" \
  "$MOD/commercial_delivery.py" \
  "$MOD/commercial_deal.py"
do
    if [ ! -f "$f" ]; then
        echo "❌ MISSING: $f"
        exit 1
    fi
    echo "✓ $f"
done

echo
echo "=== 2. BACKUP ==="

TS="$(date -u +%Y%m%d_%H%M%S)"

for f in \
  "$MOD/commercial_chain.py" \
  "$MOD/commercial_delivery.py" \
  "$MOD/commercial_deal.py"
do
    cp "$f" "$BACKUP/$(basename "$f").$TS"
done

echo "✓ BACKUP PASS"

echo
echo "=== 3. CREATE COMMERCIAL CHAIN MODEL ==="

cat > "$MOD/commercial_chain_model.py" <<'PY'
#!/usr/bin/env python3

from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_json(data: dict[str, Any]) -> bytes:
    return json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def sha256_data(data: dict[str, Any]) -> str:
    return hashlib.sha256(
        canonical_json(data)
    ).hexdigest()


def inherited_value(
    release: dict[str, Any],
) -> dict[str, Any]:

    validated = release.get(
        "validated_result",
        {}
    )

    economic = release.get(
        "economic_value",
        {}
    )

    return {
        "improvement_percent":
            validated.get(
                "improvement_percent"
            ),

        "monthly_kzt":
            economic.get(
                "monthly_kzt"
            ),

        "annual_kzt":
            economic.get(
                "annual_kzt"
            ),
    }


def build_snapshot(
    release: dict[str, Any],
) -> dict[str, Any]:

    value = inherited_value(release)

    snapshot = {
        "release_id":
            release.get("release_id"),

        "proof_id":
            release.get("proof_id"),

        "company":
            release.get("company"),

        "process":
            release.get("process"),

        **value,
    }

    return {
        "snapshot_version": "1.0",
        "source": "APPROVED_RELEASE",
        "data": snapshot,
        "sha256": sha256_data(snapshot),
    }


def build_chain_id(
    release: dict[str, Any],
) -> str:

    return (
        f"commercial_"
        f"{release.get('release_id', 'unknown')}"
    )
PY

chmod +x "$MOD/commercial_chain_model.py"

echo "✓ COMMERCIAL MODEL CREATED"

echo
echo "=== 4. COMPILE MODEL ==="

python3 -m py_compile \
    "$MOD/commercial_chain_model.py"

echo "✓ MODEL COMPILE PASS"

echo
echo "=== 5. EXISTING COMMERCIAL CHAIN AUDIT ==="

python3 \
    "$MOD/commercial_chain.py" \
    audit release_0001

echo
echo "=== 6. VALUE INTEGRITY ==="

python3 - <<'PY'
import json
from pathlib import Path

base = Path("data/market_validation")

release = json.loads(
    (
        base
        / "releases/release_0001/release.json"
    ).read_text(encoding="utf-8")
)

delivery = json.loads(
    (
        base
        / "deliveries/release_0001/delivery.json"
    ).read_text(encoding="utf-8")
)

deal = json.loads(
    (
        base
        / "deals/release_0001/deal.json"
    ).read_text(encoding="utf-8")
)

expected = {
    "improvement_percent":
        release["validated_result"][
            "improvement_percent"
        ],

    "monthly_kzt":
        release["economic_value"][
            "monthly_kzt"
        ],

    "annual_kzt":
        release["economic_value"][
            "annual_kzt"
        ],
}

delivery_value = delivery["commercial_value"]
deal_value = deal["commercial_value"]

assert delivery_value == expected, (
    f"DELIVERY VALUE MISMATCH\n"
    f"expected={expected}\n"
    f"actual={delivery_value}"
)

assert deal_value == expected, (
    f"DEAL VALUE MISMATCH\n"
    f"expected={expected}\n"
    f"actual={deal_value}"
)

print("✓ RELEASE → DELIVERY VALUE")
print("✓ RELEASE → DEAL VALUE")
print()
print("VALUE INTEGRITY PASS")
print()
print("Improvement:", expected["improvement_percent"], "%")
print("Monthly:", expected["monthly_kzt"], "₸")
print("Annual:", expected["annual_kzt"], "₸")
PY

echo
echo "=== 7. STATUS INTEGRITY ==="

python3 - <<'PY'
import json
from pathlib import Path

base = Path("data/market_validation")

release = json.loads(
    (
        base
        / "releases/release_0001/release.json"
    ).read_text(encoding="utf-8")
)

delivery = json.loads(
    (
        base
        / "deliveries/release_0001/delivery.json"
    ).read_text(encoding="utf-8")
)

deal = json.loads(
    (
        base
        / "deals/release_0001/deal.json"
    ).read_text(encoding="utf-8")
)

assert release["status"] == "APPROVED"
assert delivery["status"] == "SENT"
assert deal["status"] == "NEGOTIATION"

print("✓ RELEASE = APPROVED")
print("✓ DELIVERY = SENT")
print("✓ DEAL = NEGOTIATION")
print()
print("STATUS INTEGRITY PASS")
PY

echo
echo "=== 8. COMMERCIAL VALUE SUMMARY ==="

python3 - <<'PY'
import json
from pathlib import Path

base = Path("data/market_validation")

release = json.loads(
    (
        base
        / "releases/release_0001/release.json"
    ).read_text(encoding="utf-8")
)

deal = json.loads(
    (
        base
        / "deals/release_0001/deal.json"
    ).read_text(encoding="utf-8")
)

print()
print("CLIENT:")
print(release["company"])

print()
print("PROCESS:")
print(release["process"])

print()
print("VALIDATED IMPROVEMENT:")
print(
    release["validated_result"][
        "improvement_percent"
    ],
    "%"
)

print()
print("MONTHLY ECONOMIC VALUE:")
print(
    release["economic_value"][
        "monthly_kzt"
    ],
    "₸"
)

print()
print("ANNUAL ECONOMIC VALUE:")
print(
    release["economic_value"][
        "annual_kzt"
    ],
    "₸"
)

print()
print("DEAL STATUS:")
print(deal["status"])
PY

echo
echo "======================================"
echo "A18 COMMERCIAL OS v1.1"
echo "HARDENING BASELINE: PASS"
echo "======================================"
