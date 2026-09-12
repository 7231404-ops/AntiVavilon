#!/usr/bin/env python3

import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"
REPORT = BASE_DIR / "reports" / "executive" / "latest.md"

OUTPUT = BASE_DIR / "dashboard" / "index.html"


def load_json(name):

    path = LOG_DIR / name

    if path.exists():
        return json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )

    return {
        "status": "UNKNOWN"
    }


def build():

    watchdog = load_json(
        "a18_executive_watchdog.json"
    )

    incident = load_json(
        "a18_incident_state.json"
    )


    report_status = (
        "ONLINE"
        if REPORT.exists()
        else "MISSING"
    )


    html = f"""
<!DOCTYPE html>

<html>

<head>

<meta charset="utf-8">

<title>A18.SYSTEMS Control Center</title>

<style>

body {{
font-family: Arial;
background:#111;
color:#eee;
padding:30px;
}}

.card {{
background:#222;
padding:20px;
margin:15px;
border-radius:10px;
}}

.online {{
color:#00ff88;
font-size:22px;
}}

</style>

</head>


<body>


<h1>A18.SYSTEMS</h1>

<h2>Executive Control Center</h2>


<div class="card">

<h3>Status</h3>

<div class="online">
ONLINE
</div>

<p>
Generated:
{datetime.now()}
</p>

</div>


<div class="card">

<h3>Executive Watchdog</h3>

<pre>
{json.dumps(
watchdog,
indent=2,
ensure_ascii=False
)}
</pre>

</div>


<div class="card">

<h3>Incident Guard</h3>

<pre>
{json.dumps(
incident,
indent=2,
ensure_ascii=False
)}
</pre>

</div>


<div class="card">

<h3>Latest Executive Report</h3>

<p>
REPORT:
{report_status}
</p>

<a href="../reports/executive/latest.md">
Open latest report
</a>

</div>


</body>

</html>

"""


    OUTPUT.parent.mkdir(
        exist_ok=True
    )

    OUTPUT.write_text(
        html,
        encoding="utf-8"
    )


    print(
        OUTPUT
    )


if __name__ == "__main__":

    print(
        "=== A18 DASHBOARD v1.0 ==="
    )

    build()

