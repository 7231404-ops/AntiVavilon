# A18 KTJ DATA LINEAGE MODEL v1.0

## Principle

No analytical conclusion without source lineage.

---

## SOURCE OBJECT

Required:

source_system
source_record_id
source_timestamp
ingestion_timestamp
data_hash

---

## OPERATION OBJECT

Required:

operation_id
object_id
operation_type
event_timestamp

---

## DOCUMENT OBJECT

Required:

document_id
document_type
document_timestamp
responsible_person

---

## ANALYSIS OBJECT

Required:

analysis_id
control_id
rule_version
input_records
calculation
result

---

## DECISION OBJECT

Required:

decision_id
case_id
decision
actor
timestamp
reason

---

# LINEAGE

SOURCE
→ INGESTION
→ VALIDATION
→ NORMALIZATION
→ CORRELATION
→ CONTROL
→ RESULT
→ HUMAN REVIEW
→ DECISION
→ AUDIT

---

# DATA QUALITY STATES

VALID
PARTIAL
MISSING
CONFLICTING
DUPLICATE
UNVERIFIED

---

# IMPORTANT

Data quality failure must be reported separately from operational
anomaly.

Example:

DATA_MISSING

is not equal to:

FUEL_THEFT

