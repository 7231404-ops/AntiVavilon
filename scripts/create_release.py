#!/usr/bin/env python3
"""Генератор нового релиза: создаёт пути и скрипты по шаблону release_0002."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AUTHORITY = PROJECT_ROOT / "modules" / "a18_market_validation" / "authority"

TEMPLATES = {
    "deal": """#!/bin/bash
set -e
RELEASE_ID="{release_id}"
MOD="modules/a18_market_validation"
GUARD="$MOD/authority/canonical_writer_guard.py"
DEAL="data/market_validation/deals/{release_id}/deal.json"
echo "Creating deal for {release_id}..."
python3 - "$DEAL" <<'PY'
import json, sys
from pathlib import Path
from modules.a18_market_validation.authority.canonical_writer_guard import write_json

WRITER_ID = "{writer_id}"
deal_path = Path(sys.argv[1])
deal = {{
    "release_id": "{release_id}",
    "deal_id": "deal_{release_id}_001",
    "status": "OPEN",
    "stage": "DEAL_CREATED",
    "target_value": 3750000.0,
    "currency": "KZT",
    "commercial_state": {{
        "contract_signed": False,
        "invoice_sent": False,
        "payment_received": False,
        "revenue_realized": False
    }}
}}
if not deal_path.exists():
    write_json("deal", deal, writer_id=WRITER_ID)
    print("✓ DEAL CREATED")
else:
    print("✓ DEAL ALREADY EXISTS")
PY
""",
    "contract": """#!/bin/bash
set -e
RELEASE_ID="{release_id}"
MOD="modules/a18_market_validation"
CONTRACT="data/market_validation/contracts/{release_id}/contract.json"
DEAL="data/market_validation/deals/{release_id}/deal.json"
echo "Creating contract for {release_id}..."
python3 - "$DEAL" "$CONTRACT" <<'PY'
import json, sys
from pathlib import Path
from modules.a18_market_validation.authority.canonical_writer_guard import write_json

WRITER_ID = "{writer_id}"
deal_path = Path(sys.argv[1])
contract_path = Path(sys.argv[2])
deal = json.loads(deal_path.read_text())
contract = {{
    "release_id": "{release_id}",
    "contract_id": "contract_{release_id}_001",
    "status": "DRAFT",
    "deal_id": deal.get("deal_id"),
    "target_value": deal.get("target_value", 0),
    "currency": "KZT",
    "commercial_state": {{"signed": False, "invoice_created": False, "invoice_sent": False, "payment_received": False}}
}}
if not contract_path.exists():
    write_json("contract", contract, writer_id=WRITER_ID)
    print("✓ CONTRACT CREATED")
else:
    print("✓ CONTRACT ALREADY EXISTS")
PY
""",
}

def main():
    if len(sys.argv) < 2:
        print("Usage: create_release.py RELEASE_ID")
        sys.exit(1)
    release_id = sys.argv[1]
    # Создаём release_paths.py для нового релиза
    paths_file = AUTHORITY / f"release_paths_{release_id}.py"
    paths_content = f'''"""Канонические пути для артефактов {release_id}."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

PATHS = {{
    "release": PROJECT_ROOT / "data/market_validation/releases/{release_id}/release.json",
    "deal": PROJECT_ROOT / "data/market_validation/deals/{release_id}/deal.json",
    "contract": PROJECT_ROOT / "data/market_validation/contracts/{release_id}/contract.json",
    "invoice": PROJECT_ROOT / "data/market_validation/invoices/{release_id}/invoice.json",
    "payment": PROJECT_ROOT / "data/market_validation/payments/{release_id}/payment.json",
}}
'''
    paths_file.write_text(paths_content)
    print(f"✓ {paths_file} создан")

    # Создаём скрипты deal и contract (можно расширить)
    script_dir = PROJECT_ROOT / "scripts"
    for art in ["deal", "contract"]:
        script_path = script_dir / f"a18_commercial_{art}_{release_id}.sh"
        writer_id = f"{art}_writer_{release_id}"
        content = TEMPLATES[art].format(release_id=release_id, writer_id=writer_id)
        script_path.write_text(content)
        script_path.chmod(0o755)
        print(f"✓ {script_path} создан")

    # Добавляем writer_id в CANONICAL_WRITERS (выводим инструкцию)
    print(f"\n⚠️  Не забудьте добавить '{writer_id}' в CANONICAL_WRITERS в canonical_writer_guard.py")
    print(f"⚠️  Обновите guard_self_check.json после создания всех скриптов.")

if __name__ == "__main__":
    main()
