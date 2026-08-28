#!/usr/bin/env python3

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SHADOW = (
    ROOT
    / "08_OPERATIONAL_SHADOW"
)

REPORTS = (
    ROOT
    / "05_A18_IMPLEMENTATION"
    / "reports"
)

REGISTER = (
    SHADOW
    / "synthetic_review_simulation_register.json"
)

ANALYTICS = (
    SHADOW
    / "synthetic_review_analytics.json"
)

REPORT = (
    REPORTS
    / "SYNTHETIC_REVIEW_SIMULATION_GATE_REPORT.md"
)


ALLOWED_DECISIONS = {
    "CONFIRMED",
    "EXPLAINABLE",
    "FALSE_POSITIVE",
    "INSUFFICIENT_EVIDENCE",
}


def main():

    if not REGISTER.exists():

        raise SystemExit(
            f"SIMULATION REGISTER NOT FOUND: "
            f"{REGISTER}"
        )

    data = json.loads(
        REGISTER.read_text(
            encoding="utf-8"
        )
    )

    records = data.get(
        "records",
        []
    )

    total = len(
        records
    )

    decision_counts = Counter()

    control_stats = defaultdict(
        Counter
    )

    invalid_records = []

    reviewed = 0

    evidence_complete = 0

    for record in records:

        decision = record.get(
            "reviewer_decision"
        )

        control = record.get(
            "control_id",
            "UNKNOWN"
        )

        if decision not in ALLOWED_DECISIONS:

            invalid_records.append({
                "review_id":
                    record.get(
                        "review_id"
                    ),

                "invalid_decision":
                    decision,
            })

            continue

        reviewed += 1

        decision_counts[
            decision
        ] += 1

        control_stats[
            control
        ][
            decision
        ] += 1

        if record.get(
            "evidence_sufficient"
        ) is True:

            evidence_complete += 1

    pending = (
        total
        - reviewed
    )

    confirmed = decision_counts[
        "CONFIRMED"
    ]

    explainable = decision_counts[
        "EXPLAINABLE"
    ]

    false_positive = decision_counts[
        "FALSE_POSITIVE"
    ]

    insufficient = decision_counts[
        "INSUFFICIENT_EVIDENCE"
    ]

    false_positive_rate = (
        false_positive
        / reviewed
        * 100
        if reviewed
        else 0
    )

    confirmation_rate = (
        confirmed
        / reviewed
        * 100
        if reviewed
        else 0
    )

    evidence_completeness = (
        evidence_complete
        / reviewed
        * 100
        if reviewed
        else 0
    )

    gates = {

        "SIMULATION_REGISTER_VALID":
            len(
                invalid_records
            ) == 0,

        "ALL_RECORDS_REVIEWED":
            total > 0
            and pending == 0,

        "DECISION_ENUMERATION_VALID":
            len(
                invalid_records
            ) == 0,

        "EVIDENCE_WORKFLOW_VALID":
            reviewed > 0
            and evidence_completeness >= 75,

        "ANALYTICS_ENGINE_OPERATIONAL":
            reviewed == total,

    }

    overall_pass = all(
        gates.values()
    )

    status = (
        "SIMULATION_PASS"
        if overall_pass
        else "SIMULATION_FAIL"
    )

    output = {

        "pilot_version":
            "1.8",

        "timestamp_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "review_mode":
            "SYNTHETIC_REVIEW_SIMULATION",

        "real_human_review":
            False,

        "mode":
            "SHADOW",

        "read_only":
            True,

        "production_db_write":
            False,

        "telegram_send":
            False,

        "automated_operational_decision":
            False,

        "production_authorization":
            False,

        "data_origin":
            "SYNTHETIC_BASELINE",

        "total_records":
            total,

        "reviewed_records":
            reviewed,

        "pending_records":
            pending,

        "decision_distribution":
            dict(
                decision_counts
            ),

        "false_positive_rate":
            round(
                false_positive_rate,
                2
            ),

        "confirmation_rate":
            round(
                confirmation_rate,
                2
            ),

        "evidence_completeness":
            round(
                evidence_completeness,
                2
            ),

        "control_statistics":
            {
                key: dict(value)
                for key, value
                in control_stats.items()
            },

        "gates":
            gates,

        "status":
            status,

        "invalid_records":
            invalid_records,
    }

    ANALYTICS.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    lines = []

    lines.append(
        "# A18 KTJ SYNTHETIC REVIEW SIMULATION v1.8"
    )

    lines.append("")

    lines.append(
        "## EXECUTIVE STATUS"
    )

    lines.append("")

    lines.append(
        f"**SIMULATION STATUS:** {status}"
    )

    lines.append(
        f"**SIMULATION GATE:** "
        f"{'PASS' if overall_pass else 'FAIL'}"
    )

    lines.append(
        "**REVIEW MODE:** SYNTHETIC_REVIEW_SIMULATION"
    )

    lines.append(
        "**REAL HUMAN REVIEW:** NOT PERFORMED"
    )

    lines.append(
        "**DATA ORIGIN:** SYNTHETIC_BASELINE"
    )

    lines.append(
        "**MODE:** SHADOW / READ_ONLY"
    )

    lines.append(
        "**PRODUCTION AUTHORIZATION:** BLOCKED"
    )

    lines.append("")

    lines.append(
        "## PURPOSE"
    )

    lines.append("")

    lines.append(
        "This stage validates the technical human-review "
        "workflow and analytics engine."
    )

    lines.append(
        "It does not represent actual human review "
        "of operational cases."
    )

    lines.append(
        "It does not authorize production deployment."
    )

    lines.append("")

    lines.append(
        "## REVIEW METRICS"
    )

    lines.append("")

    lines.append(
        f"- Total records: {total}"
    )

    lines.append(
        f"- Simulated reviewed: {reviewed}"
    )

    lines.append(
        f"- Pending: {pending}"
    )

    lines.append(
        f"- Confirmed: {confirmed}"
    )

    lines.append(
        f"- Explainable: {explainable}"
    )

    lines.append(
        f"- False Positive: {false_positive}"
    )

    lines.append(
        f"- Insufficient Evidence: {insufficient}"
    )

    lines.append("")

    lines.append(
        "## RATES"
    )

    lines.append("")

    lines.append(
        f"- Simulated False Positive Rate: "
        f"{false_positive_rate:.2f}%"
    )

    lines.append(
        f"- Simulated Confirmation Rate: "
        f"{confirmation_rate:.2f}%"
    )

    lines.append(
        f"- Evidence Completeness: "
        f"{evidence_completeness:.2f}%"
    )

    lines.append("")

    lines.append(
        "## SIMULATION GATES"
    )

    lines.append("")

    for name, passed in gates.items():

        lines.append(
            f"- "
            f"{'PASS' if passed else 'FAIL'}"
            f" — {name}"
        )

    lines.append("")

    lines.append(
        "## IMPORTANT DISTINCTION"
    )

    lines.append("")

    lines.append(
        "SIMULATION_PASS does NOT equal "
        "OPERATIONAL_GO."
    )

    lines.append("")

    lines.append(
        "The synthetic simulation confirms that "
        "the review workflow and analytics engine "
        "operate correctly."
    )

    lines.append("")

    lines.append(
        "Real operational data must still undergo "
        "actual human review."
    )

    lines.append("")

    lines.append(
        "## NEXT STAGE"
    )

    lines.append("")

    lines.append(
        "Proceed to REAL HUMAN REVIEW using "
        "approved operational data only."
    )

    lines.append("")

    lines.append(
        "Required:"
    )

    lines.append(
        "- Approved data source."
    )

    lines.append(
        "- Named reviewer."
    )

    lines.append(
        "- Review timestamp."
    )

    lines.append(
        "- Evidence assessment."
    )

    lines.append(
        "- Reviewer decision."
    )

    lines.append(
        "- Reviewer comment."
    )

    lines.append("")

    lines.append(
        "## SAFETY"
    )

    lines.append("")

    lines.append(
        "PRODUCTION_SEND: BLOCKED"
    )

    lines.append(
        "TELEGRAM_SEND: NOT_EXECUTED"
    )

    lines.append(
        "PRODUCTION_JOURNAL: NOT_MODIFIED"
    )

    lines.append(
        "AUTOMATED_OPERATIONAL_DECISION: DISABLED"
    )

    lines.append(
        "REAL_HUMAN_REVIEW: NOT_PERFORMED"
    )

    lines.append(
        "PRODUCTION_AUTHORIZATION: BLOCKED"
    )

    REPORT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(
        "SYNTHETIC_REVIEW_GATE:",
        "PASS"
        if overall_pass
        else "FAIL"
    )

    print(
        "STATUS:",
        status
    )

    print(
        "TOTAL_RECORDS:",
        total
    )

    print(
        "REVIEWED:",
        reviewed
    )

    print(
        "PENDING:",
        pending
    )

    print(
        "FALSE_POSITIVE_RATE:",
        f"{false_positive_rate:.2f}%"
    )

    print(
        "CONFIRMATION_RATE:",
        f"{confirmation_rate:.2f}%"
    )

    print(
        "EVIDENCE_COMPLETENESS:",
        f"{evidence_completeness:.2f}%"
    )

    print(
        "ANALYTICS:",
        ANALYTICS
    )

    print(
        "REPORT:",
        REPORT
    )


if __name__ == "__main__":
    main()

