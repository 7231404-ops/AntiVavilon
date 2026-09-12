#!/usr/bin/env python3

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"


class A18Handler(BaseHTTPRequestHandler):

    def send_json(self, data):

        self.send_response(200)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.end_headers()

        self.wfile.write(
            json.dumps(
                data,
                indent=2,
                ensure_ascii=False
            ).encode()
        )


    def do_GET(self):

        if self.path == "/health":

            self.send_json(
                {
                    "A18_SYSTEMS":"ONLINE",
                    "service":"API",
                    "status":"READY"
                }
            )


        elif self.path == "/status":

            watchdog = {}

            file = LOG_DIR / "a18_executive_watchdog.json"

            if file.exists():

                watchdog = json.loads(
                    file.read_text(
                        encoding="utf-8"
                    )
                )


            self.send_json(
                watchdog
            )


        elif self.path == "/incidents":

            file = LOG_DIR / "a18_incident_state.json"

            if file.exists():

                self.send_json(
                    json.loads(
                        file.read_text(
                            encoding="utf-8"
                        )
                    )
                )

            else:

                self.send_json(
                    {
                        "status":"UNKNOWN"
                    }
                )


        else:

            self.send_json(
                {
                    "error":"not found"
                }
            )


def main():

    print(
        "=== A18 API v1.0 ==="
    )

    print(
        "http://127.0.0.1:8090"
    )

    server = HTTPServer(
        ("0.0.0.0",8090),
        A18Handler
    )

    server.serve_forever()


if __name__ == "__main__":
    main()
