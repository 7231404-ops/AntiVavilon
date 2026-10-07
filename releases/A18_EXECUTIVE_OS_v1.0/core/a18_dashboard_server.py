#!/usr/bin/env python3

"""
A18.SYSTEMS
Dashboard Server v1.0

HTTP интерфейс управленческого контура.
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from datetime import datetime


HOST = "0.0.0.0"
PORT = 8088


def get_dashboard_state():

    return {

        "system": "A18.SYSTEMS",

        "layer": "Dashboard Server",

        "timestamp":
            datetime.now().isoformat(),

        "enterprise_status":
            "UNDER MANAGEMENT",

        "control_center":
            "ONLINE",

        "owner_dashboard":
            "READY",

        "audit":
            "READY",

        "pilot":
            "READY",

        "effect_measurement":
            "ACTIVE",

        "next_action":
            "OWNER DECISION",

        "status":
            "A18 DASHBOARD ONLINE"
    }


class DashboardHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/dashboard" or self.path == "/":

            data = json.dumps(
                get_dashboard_state(),
                ensure_ascii=False,
                indent=4
            )

            self.send_response(200)

            self.send_header(
                "Content-Type",
                "application/json; charset=utf-8"
            )

            self.end_headers()

            self.wfile.write(
                data.encode("utf-8")
            )

        else:

            self.send_response(404)

            self.end_headers()


def main():

    print("\n=== A18 DASHBOARD SERVER v1.0 ===\n")

    print(
        f"SERVER: http://localhost:{PORT}/dashboard"
    )

    print(
        "STATUS: ONLINE"
    )

    server = HTTPServer(
        (HOST, PORT),
        DashboardHandler
    )

    server.serve_forever()


if __name__ == "__main__":
    main()
