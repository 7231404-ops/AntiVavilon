# Canonical Writer Guard

Защищает запись канонических артефактов (deal, contract, invoice, payment) от неавторизованных изменений.

## Быстрый старт

```python
from modules.a18_market_validation.authority.canonical_writer_guard import authorize, write_json

authorize("deal", "deal_writer_v2.5", data=deal_dict)
write_json("deal", deal_dict, writer_id="deal_writer_v2.5")

## 4. Тест‑сьют для pre‑commit (опционально)

```bash
cat > tests/test_guard.py << 'EOF'
import sys
import json
from pathlib import Path
from modules.a18_market_validation.authority.canonical_writer_guard import write_json

def test_unauthorized_writer_blocked():
    try:
        write_json("deal", {"test": "hack"}, writer_id="hacker")
        print("FAIL: Unauthorized writer should be blocked")
        sys.exit(1)
    except PermissionError:
        print("PASS: Unauthorized writer blocked")

if __name__ == "__main__":
    test_unauthorized_writer_blocked()
