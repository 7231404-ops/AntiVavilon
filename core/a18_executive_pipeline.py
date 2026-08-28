#!/usr/bin/env python3

from core.a18_data_adapter import context_to_text
from core.a18_report_engine import build_executive_report
from core.a18_report_storage import save_report


def run_pipeline():

    print("=== A18 EXECUTIVE PIPELINE ===")

    print("[1] Reading Mustang Core...")
    context = context_to_text()

    print("[2] Generating AI report...")
    report = build_executive_report(context)

    print("[3] Saving report...")
    filename = save_report(report)

    print()
    print("REPORT SAVED:")
    print(filename)

    return filename


if __name__ == "__main__":

    run_pipeline()
