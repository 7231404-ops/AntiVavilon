# A18 KTJ CONTROLLED PILOT SCOPE

## PILOT MODE

**SHADOW / READ_ONLY**

---

## ALLOWED

- Read operational data.
- Analyze synthetic or approved pilot data.
- Generate control findings.
- Generate evidence chains.
- Produce management reports.
- Conduct human review.
- Measure false positives.
- Measure false negatives.
- Measure operational usefulness.

---

## BLOCKED

- Production DB mutation.
- Autonomous corrective actions.
- Automated disciplinary decisions.
- Telegram production alerts.
- Automatic external notifications.
- Unreviewed operational escalation.

---

## PILOT OBJECTIVE

Validate whether A18 KTJ can reliably detect operational
control signals using real approved data while preserving
human oversight.

---

## PILOT PHASES

### PHASE 1 — DATA VALIDATION

Validate:

- data completeness;
- identifiers;
- document linkage;
- timestamp consistency;
- source reliability.

### PHASE 2 — SHADOW EXECUTION

Run Control Engine without operational mutation.

### PHASE 3 — HUMAN REVIEW

Review detected cases.

Classify:

- confirmed;
- explainable;
- false positive;
- insufficient evidence.

### PHASE 4 — METRIC COLLECTION

Measure:

- detection rate;
- false positive rate;
- review workload;
- evidence completeness;
- control usefulness.

### PHASE 5 — MANAGEMENT REVIEW

Evaluate whether the system provides actionable
management information.

---

## PILOT OUTPUT

The pilot should produce:

- weekly control report;
- exception register;
- evidence package;
- reviewer feedback;
- KPI summary;
- recommendation for next stage.
