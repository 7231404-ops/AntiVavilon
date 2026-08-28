#!/usr/bin/env python3
"""
A18 Commercial Readiness Gate v1.0
Проверяет наличие ключевых артефактов для выхода на рынок.
"""
import os

checks = {
    "POSITIONING": "docs/strategy/A18_GO_TO_MARKET_v1.0.md",
    "MARKET STRATEGY": "docs/strategy/A18_GO_TO_MARKET_v1.0.md",
    "PILOT PACKAGE": "docs/strategy/A18_COMMERCIAL_PILOT_PACKAGE_v1.0.md",
    "ROI ENGINE": "core/roi_intelligence.py",
    "EVIDENCE PACKAGE": "docs/evidence_package.md",
    "CUSTOMER INPUT": "CUSTOMER_DATA_READY",
    "REFERENCE CASE": "REFERENCE_READY"
}

print("=== A18 Commercial Readiness Gate ===")
all_pass = True
for name, path in checks.items():
    if name in ["CUSTOMER INPUT", "REFERENCE CASE"]:
        status = "WAITING"
        all_pass = False
    elif os.path.exists(path):
        status = "PASS"
    else:
        status = "FAIL"
        all_pass = False
    print(f"{name:<25} {status}")

if all_pass:
    print("\n✅ COMMERCIAL GATE PASSED")
else:
    print("\n⛔ COMMERCIAL GATE NOT PASSED")
