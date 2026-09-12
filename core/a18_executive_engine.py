#!/usr/bin/env python3

from core.a18_data_adapter import context_to_text
from core.a18_report_engine import build_executive_report


def run_executive_analysis():

    print("=== A18 EXECUTIVE INTELLIGENCE ENGINE ===")

    print()
    print("[1] Loading Mustang Core data...")

    context = context_to_text()

    print("[2] Sending context to A18 AI Core...")

    report = build_executive_report(
        context
    )

    print()
    print(report)


if __name__ == "__main__":

    run_executive_analysis()
