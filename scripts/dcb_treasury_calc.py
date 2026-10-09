#!/usr/bin/env python3
import json, os

SPEC_PATH = os.path.expanduser("~/AntiVavilon/data/fintech/kcell_dcb_spec.json")
LEDGER_PATH = os.path.expanduser("~/AntiVavilon/data/fintech/ogo_ledger.jsonl")

# Фиксация базового среза бонусов OGO (привязка 1 OGO = 1 KZT)
def get_ogo_balance():
    if not os.path.exists(LEDGER_PATH):
        with open(LEDGER_PATH, "w", encoding="utf-8") as f:
            f.write(json.dumps({"ts": "2026-10-09 12:00:00", "type": "GENESIS", "ogo_units": 0, "kzt_equiv": 0.0}) + "\n")
        return 0.0
    total = 0.0
    with open(LEDGER_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                total += data.get("kzt_equiv", 0.0)
    return total

if __name__ == "__main__":
    balance = get_ogo_balance()
    print("=" * 60)
    print("CITADEL A18 // СУБСЧЕТ DCB & OGO-БОНУСОВ (KCELL/ACTIV)")
    print(f"Статус шлюза: АКТИВЕН (Без комиссии)")
    print(f"Курс конверсии: 1 OGO = 1.00 KZT")
    print(f"Текущий баланс резерва: {balance:,.2f} KZT (OGO)")
    print(f"Лимит разовой транзакции: 100 000.00 KZT")
    print("=" * 60)
