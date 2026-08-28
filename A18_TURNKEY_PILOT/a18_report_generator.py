#!/usr/bin/env python3
import json
from datetime import datetime

# Имитация данных из A18RiskResult (в будущем будет браться из базы или Redis)
report_data = {
    "date": datetime.now().strftime("%Y-%m-%d"),
    "fleet": "TCHe20 (KTJ)",
    "employees": 24,
    "risk_status": "🟡 CAUTION",
    "fatigue_score": 68.4,
    "contributors": ["night shift (4)", "schedule density"],
    "recommendation": "Увеличить перерывы и сократить ночные смены на 2 дня."
}

print("=" * 50)
print("A18 EXECUTIVE RISK BRIEF")
print("=" * 50)
print(f"Date: {report_data['date']}")
print(f"Fleet/Site: {report_data['fleet']}")
print(f"Employees/Shifts: {report_data['employees']}")
print(f"\nRISK STATUS: {report_data['risk_status']}")
print(f"Risk_fatigue: {report_data['fatigue_score']}")
print(f"\nMain contributors:")
for i, item in enumerate(report_data['contributors'], 1):
    print(f"  {i}. {item}")
print(f"\nA18 Recommendation: {report_data['recommendation']}")
print("=" * 50)
