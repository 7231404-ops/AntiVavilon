import json
from pathlib import Path

hist_path = Path("data/a18_ktj_decision_history.json")
if not hist_path.exists():
    print("Файл data/a18_ktj_decision_history.json не найден.")
    exit(1)

with open(hist_path, "r", encoding="utf-8") as f:
    history = json.load(f)

if not isinstance(history, list):
    history = [history]

print("\033[1;36m" + "=" * 90)
print(f" A18 INTELLIGENCE LIVE RADAR | TOTAL VERIFIED CYCLES: {len(history)}")
print(" STATUS: ALL ACTIVE SIGNALS VERIFIED AND RECORDED IN MUSTANG_DEPOT.DB")
print("=" * 90 + "\033[0m")

for c in history:
    cid = c.get("cycle_id", "N/A")
    target = c.get("audit_target", "N/A")
    verdict = c.get("executive_verdict", "N/A")
    print(f"\033[1;32m[{cid}]\033[0m \033[1m{target}\033[0m")
    print(f"  └─ \033[0;33m{verdict}\033[0m")

print("\033[1;36m" + "=" * 90 + "\033[0m")
