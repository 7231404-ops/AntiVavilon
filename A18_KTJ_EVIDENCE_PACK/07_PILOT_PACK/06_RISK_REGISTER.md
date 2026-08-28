# A18 KTJ PILOT RISK REGISTER

| Risk | Impact | Mitigation |
|---|---|---|
| False Positive | High | Human review |
| False Negative | High | Regression testing |
| Incomplete Data | High | Data validation |
| Wrong Document Link | High | Evidence traceability |
| Telemetry Error | Medium | Cross-source validation |
| Normative Data Error | High | Controlled reference data |
| Duplicate Events | Medium | Duplicate detection |
| Overinterpretation | High | Signal ≠ violation |
| Unauthorized Mutation | Critical | Read-only architecture |
| Notification Error | High | Telegram disabled |
| Evidence Loss | Critical | Immutable audit trail |

---

## PRINCIPLE

The system must prefer:

**transparent uncertainty**

over

**unsupported certainty**.

A control signal is a reason to investigate,
not automatically a reason to accuse.
