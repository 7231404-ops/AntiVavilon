#!/usr/bin/env python3

"""
A18.SYSTEMS
Dashboard Server v2.0

Read-only Executive Control Center.

Architecture:

    Dashboard
        |
        | READ ONLY
        v
    A18 Executive Service
        |
        v
    Sovereign DB
        |
        +-- pipeline
        +-- clients
        +-- deals
        +-- enterprises
        +-- web_leads
        +-- event_log

The Dashboard does not modify business data.
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime
from pathlib import Path
import json
import html
import os
import sqlite3

from core.a18_action_integrity import evaluate_action, summarize

from a18_os.core.database import (
    DEFAULT_DB,
    integrity_check,
)

from a18_os.modules.executive.service import (
    build_daily_report,
)


HOST = "0.0.0.0"
PORT = 8088

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = DEFAULT_DB


def json_response(data):
    return json.dumps(
        data,
        ensure_ascii=False,
        indent=2,
    )


def database_status():
    try:
        integrity = integrity_check()

        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("SELECT 1")

        return {
            "status": "ONLINE",
            "database": DB_PATH.name,
            "integrity": integrity,
        }

    except Exception as exc:
        return {
            "status": "ERROR",
            "database": DB_PATH.name,
            "integrity": "ERROR",
            "error": str(exc),
        }


def pipeline_status():
    try:
        with sqlite3.connect(DB_PATH) as conn:

            active_pipeline = conn.execute("""
                SELECT
                    COALESCE(
                        SUM(CAST(potential AS REAL)),
                        0
                    )
                FROM pipeline
                WHERE stage NOT IN ('completed', 'closed')
                  AND CAST(potential AS REAL) > 0
            """).fetchone()[0]

            active_deals = conn.execute("""
                SELECT COUNT(*)
                FROM pipeline
                WHERE stage NOT IN ('completed', 'closed')
                  AND CAST(potential AS REAL) > 0
            """).fetchone()[0]

            overdue = conn.execute("""
                SELECT COUNT(*)
                FROM pipeline
                WHERE next_step_deadline IS NOT NULL
                  AND DATE(next_step_deadline) < DATE('now')
                  AND stage NOT IN ('completed', 'closed')
            """).fetchone()[0]

            without_deadline = conn.execute("""
                SELECT COUNT(*)
                FROM pipeline
                WHERE stage NOT IN ('completed', 'closed')
                  AND CAST(potential AS REAL) > 0
                  AND (
                      next_step_deadline IS NULL
                      OR TRIM(next_step_deadline) = ''
                  )
            """).fetchone()[0]

            rows = conn.execute("""
                SELECT
                    id,
                    client,
                    product,
                    stage,
                    potential,
                    next_step,
                    next_step_deadline
                FROM pipeline
                WHERE stage NOT IN ('completed', 'closed')
                ORDER BY CAST(potential AS REAL) DESC
            """).fetchall()

        actions = []

        for row in rows:

            integrity = evaluate_action(
                row[5],
                row[6],
            )

            actions.append({
                "id": row[0],
                "client": row[1],
                "product": row[2],
                "stage": row[3],
                "potential": float(row[4] or 0),
                "next_step": row[5] or "",
                "deadline": row[6],
                "action_integrity":
                    integrity["action_integrity"],
                "priority":
                    integrity["priority"],
            })

        action_integrity = summarize(actions)

        return {
            "active_pipeline_kzt": float(
                active_pipeline or 0
            ),
            "active_deals": active_deals,
            "overdue": overdue,
            "without_deadline": without_deadline,
            "actions": actions,
            "action_integrity": action_integrity,
        }

    except Exception as exc:

        return {
            "status": "ERROR",
            "error": str(exc),
        }

def service_status():

    result = {}

    services = [
        "a18-executive-scheduler",
        "a18-executive-watchdog",
        "a18-incident-guard",
        "a18-self-healing",
    ]

    service_root = BASE_DIR / "service"

    for service in services:

        supervise = (
            service_root
            / service
            / "supervise"
        )

        run_file = (
            service_root
            / service
            / "run"
        )

        if not run_file.exists():
            result[service] = "NOT_REGISTERED"

        elif supervise.exists():
            result[service] = "SUPERVISED"

        else:
            result[service] = "REGISTERED"

    return result


def build_dashboard():

    report = build_daily_report()
    database = database_status()
    pipeline = pipeline_status()

    return {

        "system": "A18.SYSTEMS",

        "layer": "Executive Control Center",

        "version": "2.0",

        "timestamp":
            datetime.now().isoformat(),

        "database":
            database,

        "business":
            pipeline,

        "executive":
            report,

        "services":
            service_status(),

        "principles": {
            "source_of_truth":
                "mustang_depot.db",

            "dashboard_mode":
                "READ_ONLY",

            "automation_policy":
                "PROCESS_FIRST"
        },

        "status":
            "A18 DASHBOARD ONLINE"
    }


def esc(value):

    return html.escape(
        str(value or "")
    )


def money(value):

    return (
        f"{float(value or 0):,.0f}"
        .replace(",", " ")
        + " ₸"
    )


def dashboard_html(data):

    db = data["database"]
    business = data["business"]
    executive = data["executive"]

    integrity_summary = business.get(
        "action_integrity",
        {}
    )

    integrity_status = integrity_summary.get(
        "status",
        "UNKNOWN"
    )

    db_status = esc(
        db.get("status")
    )

    integrity = esc(
        db.get("integrity")
    )

    actions = business.get(
        "actions",
        []
    )

    rows = ""

    for item in actions[:10]:

        deadline = (
            item["deadline"]
            if item["deadline"]
            else "НЕ ЗАДАН"
        )

        warning = ""

        if not item["deadline"]:
            warning = (
                ' <span class="warning">'
                '⚠ ACTION WITHOUT DEADLINE'
                '</span>'
            )

        rows += f"""
        <tr>
          <td>
            <b>{esc(item["client"])}</b>
          </td>

          <td>
            {esc(item["product"])}
          </td>

          <td>
            {esc(item["stage"])}
          </td>

          <td>
            {money(item["potential"])}
          </td>

          <td>
            {esc(item["next_step"])}
            {warning}
          </td>

          <td>
            {esc(deadline)}
          </td>

          <td>
            <b class="{(
                "warning"
                if item.get("action_integrity")
                != "OK"
                else "ok"
            )}">
              {esc(
                  item.get(
                      "action_integrity",
                      "UNKNOWN"
                  )
              )}
            </b>

            <br>

            <span class="priority">
              {esc(
                  item.get(
                      "priority",
                      "NORMAL"
                  )
              )}
            </span>
          </td>
        </tr>
        """

    focus = executive.get(
        "today_focus",
        "Не определено"
    )

    services_html = ""

    for name, status in data[
        "services"
    ].items():

        services_html += f"""
        <div class="service">
          <b>{esc(name)}</b>
          <span>{esc(status)}</span>
        </div>
        """

    integrity_class = (
        "ok"
        if integrity_status == "OK"
        else "warning"
    )

    integrity_banner = f"""
    <div class="card integrity-card">

      <div class="integrity-header">

        <div>
          <div class="label">
            Action Integrity
          </div>

          <div class="value {integrity_class}">
            {esc(integrity_status)}
          </div>
        </div>

        <div class="integrity-badge {integrity_class}">
          READ ONLY
        </div>

      </div>

      <div class="integrity-grid">

        <div>
          <span class="integrity-number">
            {integrity_summary.get("total", 0)}
          </span>
          <span class="integrity-label">
            ACTIVE ACTIONS
          </span>
        </div>

        <div>
          <span class="integrity-number">
            {integrity_summary.get("ok", 0)}
          </span>
          <span class="integrity-label">
            READY
          </span>
        </div>

        <div>
          <span class="integrity-number warning">
            {integrity_summary.get("no_deadline", 0)}
          </span>
          <span class="integrity-label">
            WITHOUT DEADLINE
          </span>
        </div>

        <div>
          <span class="integrity-number">
            {integrity_summary.get("overdue", 0)}
          </span>
          <span class="integrity-label">
            OVERDUE
          </span>
        </div>

        <div>
          <span class="integrity-number">
            {integrity_summary.get("no_next_step", 0)}
          </span>
          <span class="integrity-label">
            WITHOUT NEXT STEP
          </span>
        </div>

        <div>
          <span class="integrity-number">
            {integrity_summary.get("critical", 0)}
          </span>
          <span class="integrity-label">
            CRITICAL
          </span>
        </div>

      </div>

    </div>
    """


    return f"""
<!DOCTYPE html>

<html lang="ru">

<head>

<meta charset="utf-8">

<meta name="viewport"
      content="width=device-width,initial-scale=1">

<meta http-equiv="refresh"
      content="30">

<title>A18.SYSTEMS — Executive Control Center</title>

<style>

body {{
    font-family:
      system-ui,
      -apple-system,
      BlinkMacSystemFont,
      "Segoe UI",
      sans-serif;

    margin: 0;
    background: #101318;
    color: #f1f3f5;
}}

header {{
    padding: 28px;
    background: #171b21;
    border-bottom: 1px solid #303640;
}}

h1 {{
    margin: 0 0 6px 0;
}}

.subtitle {{
    color: #9da5b1;
}}

.container {{
    padding: 24px;
    max-width: 1500px;
    margin: auto;
}}

.grid {{
    display: grid;
    grid-template-columns:
      repeat(auto-fit,minmax(220px,1fr));
    gap: 16px;
    margin-bottom: 24px;
}}

.card {{
    background: #181d24;
    border: 1px solid #303640;
    border-radius: 12px;
    padding: 20px;
}}

.label {{
    color: #9da5b1;
    font-size: 13px;
    text-transform: uppercase;
}}

.value {{
    font-size: 28px;
    font-weight: 700;
    margin-top: 8px;
}}

.ok {{
    color: #72d572;
}}

.warning {{
    color: #f5c451;
    font-weight: 700;
}}

.focus {{
    font-size: 20px;
    line-height: 1.5;
}}

table {{
    width: 100%;
    border-collapse: collapse;
    background: #181d24;
}}

th, td {{
    text-align: left;
    padding: 12px;
    border-bottom: 1px solid #303640;
    vertical-align: top;
}}

th {{
    color: #9da5b1;
    font-size: 12px;
    text-transform: uppercase;
}}

.service {{
    display: flex;
    justify-content: space-between;
    padding: 10px 0;
    border-bottom: 1px solid #303640;
}}

.integrity-card {{
    border-left: 4px solid #f5c451;
}}

.integrity-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
}}

.integrity-badge {{
    border: 1px solid #303640;
    border-radius: 999px;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 700;
}}

.integrity-grid {{
    display: grid;
    grid-template-columns:
      repeat(auto-fit,minmax(130px,1fr));
    gap: 12px;
    margin-top: 20px;
}}

.integrity-grid > div {{
    background: #101318;
    border: 1px solid #303640;
    border-radius: 10px;
    padding: 14px;
}}

.integrity-number {{
    display: block;
    font-size: 24px;
    font-weight: 700;
}}

.integrity-label {{
    display: block;
    color: #9da5b1;
    font-size: 10px;
    margin-top: 4px;
}}

.priority {{
    color: #9da5b1;
    font-size: 11px;
}}

.footer {{
    color: #7f8792;
    margin-top: 24px;
    font-size: 12px;
}}

@media(max-width:800px) {{
    .container {{
        padding: 12px;
    }}

    table {{
        font-size: 12px;
    }}
}}

</style>

</head>

<body>

<header>

<h1>A18.SYSTEMS</h1>

<div class="subtitle">
Executive Control Center v2.0
</div>

</header>

<div class="container">

<div class="grid">

<div class="card">
<div class="label">System</div>
<div class="value ok">ONLINE</div>
</div>

<div class="card">
<div class="label">Sovereign DB</div>
<div class="value {("ok" if db_status == "ONLINE" else "warning")}">
{db_status}
</div>
<div class="subtitle">
Integrity: {integrity}
</div>
</div>

<div class="card">
<div class="label">Active Pipeline</div>
<div class="value">
{money(business.get("active_pipeline_kzt", 0))}
</div>
</div>

<div class="card">
<div class="label">Active Deals</div>
<div class="value">
{business.get("active_deals", 0)}
</div>
</div>

<div class="card">
<div class="label">Overdue</div>
<div class="value">
{business.get("overdue", 0)}
</div>
</div>

<div class="card">
<div class="label">Without Deadline</div>
<div class="value warning">
{business.get("without_deadline", 0)}
</div>
</div>

</div>

<div class="card">

<div class="label">
Decision of the Day
</div>

<div class="focus">
{esc(focus)}
</div>

</div>

<br>

{integrity_banner}

<br>

<div class="card">

<h2>Executive Pipeline</h2>

<div style="overflow-x:auto">

<table>

<thead>

<tr>
<th>Client</th>
<th>Product</th>
<th>Stage</th>
<th>Potential</th>
<th>Next Step</th>
<th>Deadline</th>
<th>Integrity</th>
</tr>

</thead>

<tbody>

{rows if rows else """
<tr>
<td colspan="6">
No active pipeline records.
</td>
</tr>
"""}

</tbody>

</table>

</div>

</div>

<br>

<div class="card">

<h2>Services</h2>

{services_html}

</div>

<div class="footer">

A18.SYSTEMS · READ ONLY ·
Source of Truth:
{esc(db.get("database"))}
<br>
Generated:
{esc(data.get("timestamp"))}

</div>

</div>

</body>

</html>
"""


class DashboardHandler(
    BaseHTTPRequestHandler
):

    def log_message(
        self,
        format,
        *args
    ):
        print(
            "[A18 DASHBOARD]",
            format % args
        )

    def send_json(
        self,
        payload,
        status=200
    ):

        body = json_response(
            payload
        ).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(body))
        )

        self.send_header(
            "Cache-Control",
            "no-store"
        )

        self.end_headers()

        self.wfile.write(body)

    def send_html(
        self,
        body,
        status=200
    ):

        encoded = body.encode(
            "utf-8"
        )

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "text/html; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(encoded))
        )

        self.send_header(
            "Cache-Control",
            "no-store"
        )

        self.end_headers()

        self.wfile.write(encoded)

    def do_GET(self):

        try:

            if self.path in (
                "/",
                "/dashboard"
            ):

                self.send_html(
                    dashboard_html(
                        build_dashboard()
                    )
                )

                return

            if self.path == "/api/dashboard":

                self.send_json(
                    build_dashboard()
                )

                return

            if self.path == "/api/health":

                self.send_json({
                    "system":
                        "A18.SYSTEMS",

                    "database":
                        database_status(),

                    "services":
                        service_status(),

                    "timestamp":
                        datetime.now().isoformat()
                })

                return

            if self.path == "/api/pipeline":

                self.send_json(
                    pipeline_status()
                )

                return

            if self.path == "/api/action-integrity":

                business = pipeline_status()

                self.send_json(
                    business.get(
                        "action_integrity",
                        {}
                    )
                )

                return

            if self.path == "/api/executive":

                self.send_json(
                    build_daily_report()
                )

                return

            self.send_json(
                {
                    "error":
                        "Not Found",

                    "available": [
                        "/",
                        "/dashboard",
                        "/api/dashboard",
                        "/api/health",
                        "/api/pipeline",
                        "/api/executive"
                    ]
                },
                404
            )

        except Exception as exc:

            self.send_json(
                {
                    "error":
                        "Dashboard failure",

                    "message":
                        str(exc)
                },
                500
            )


def main():

    print()
    print(
        "=== A18 DASHBOARD SERVER v2.0 ==="
    )
    print(
        f"SERVER: http://localhost:{PORT}/dashboard"
    )
    print(
        "MODE: READ ONLY"
    )
    print(
        f"SOVEREIGN DB: {DB_PATH}"
    )
    print()

    server = HTTPServer(
        (HOST, PORT),
        DashboardHandler
    )

    try:
        server.serve_forever()

    except KeyboardInterrupt:

        print(
            "\nA18 DASHBOARD STOPPED"
        )

    finally:

        server.server_close()


if __name__ == "__main__":
    main()
