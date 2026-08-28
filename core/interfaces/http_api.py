#!/usr/bin/env python
"""Минимальный HTTP API для A18 Golden Workflow с событиями, логами и дашбордом."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import json
import hashlib
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from core.workflows.golden_workflow import GoldenWorkflow
from core.storage.db import init_db
from core.storage.event_repository import EventRepository
from core.storage.evidence_repository import EvidenceRepository
from core.storage.verification_repository import VerificationRepository
from core.contracts.models import Evidence, Verification
from core.events.event import Event
from core.observability.reader import get_recent_logs


def save_result(result):
    """Сохраняет результат workflow в БД."""
    init_db()

    evidence_dict = result["evidence"]
    EvidenceRepository.save(Evidence(
        evidence_id=evidence_dict["evidence_id"],
        source=evidence_dict["source"],
        type=evidence_dict["type"],
        created_at=evidence_dict["created_at"],
        sha256=evidence_dict["sha256"],
        object_uri=evidence_dict["object_uri"],
        workflow_id=evidence_dict["workflow_id"],
        decision_id=evidence_dict["decision_id"],
        task_id=evidence_dict["task_id"],
        agent_id=evidence_dict["agent_id"],
        status=evidence_dict["status"],
    ))

    verification_dict = result["verification"]
    VerificationRepository.save(Verification(
        verification_id=verification_dict["verification_id"],
        evidence_id=verification_dict["evidence_id"],
        policy=verification_dict["policy"],
        checked_at=verification_dict["checked_at"],
        verifier=verification_dict["verifier"],
        result=verification_dict["result"],
        reason=verification_dict["reason"],
    ))

    for ev in result["events"]:
        EventRepository.save(Event(
            event_id=ev["event_id"],
            event_type=ev["event_type"],
            event_version=ev["event_version"],
            occurred_at=ev["occurred_at"],
            producer=ev["producer"],
            correlation_id=ev["correlation_id"],
            causation_id=ev["causation_id"],
            payload=ev["payload"],
        ))


class A18Handler(BaseHTTPRequestHandler):

    def _send_json(self, status: int, data):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def _send_html(self, html: str):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))


    def _get_system_passport(self):
        """Собирает B2B-паспорт системы из доступных метрик."""
        import platform, os, time, sqlite3
        from datetime import datetime, timezone

        passport = {
            "system": {
                "hostname": platform.node(),
                "os": platform.system(),
                "os_release": platform.release(),
                "python_version": platform.python_version(),
                "uptime_seconds": int(time.time() - os.stat("core").st_mtime) if os.path.exists("core") else None,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
            "database": {
                "path": "data/a18_foundation.db",
                "exists": os.path.exists("data/a18_foundation.db"),
            },
            "counts": {},
        }

        # Считаем события/evidence/verification из SQLite, если БД существует
        try:
            conn = sqlite3.connect("data/a18_foundation.db")
            cursor = conn.cursor()
            for table in ["events", "evidence", "verification"]:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                passport["counts"][table] = cursor.fetchone()[0]
            conn.close()
        except Exception:
            passport["counts"] = {"error": "database unavailable"}

        return passport

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/health':
            self._send_json(200, {"status": "ok", "service": "a18-golden-workflow"})
        elif parsed.path == '/events':
            try:
                from urllib.parse import parse_qs
                qs = parse_qs(parsed.query)
                correlation = qs.get('correlation', [None])[0]
                event_type = qs.get('type', [None])[0]
                events = EventRepository.get_recent_filtered(
                    correlation_id=correlation,
                    event_type=event_type,
                    limit=50
                )
                self._send_json(200, {
                    "count": len(events),
                    "events": [e.to_dict() for e in events]
                })
            except Exception as e:
                self._send_json(500, {"error": str(e)})
        elif parsed.path == '/events/csv':
            try:
                from urllib.parse import parse_qs
                import csv, io
                qs = parse_qs(parsed.query)
                correlation = qs.get('correlation', [None])[0]
                event_type = qs.get('type', [None])[0]
                events = EventRepository.get_recent_filtered(
                    correlation_id=correlation,
                    event_type=event_type,
                    limit=50
                )
                output = io.StringIO()
                writer = csv.writer(output)
                writer.writerow(["event_id", "event_type", "occurred_at", "correlation_id", "producer"])
                for e in events:
                    writer.writerow([e.event_id, e.event_type, e.occurred_at, e.correlation_id, e.producer])
                self.send_response(200)
                self.send_header('Content-Type', 'text/csv; charset=utf-8')
                self.end_headers()
                self.wfile.write(output.getvalue().encode('utf-8'))
            except Exception as e:
                self._send_json(500, {"error": str(e)})
        elif parsed.path == '/passport':
            try:
                passport = self._get_system_passport()
                self._send_json(200, passport)
            except Exception as e:
                self._send_json(500, {"error": str(e)})
        elif parsed.path == '/logs':
            try:
                logs = get_recent_logs(limit=20)
                self._send_json(200, {
                    "count": len(logs),
                    "logs": logs
                })
            except Exception as e:
                self._send_json(500, {"error": str(e)})
        elif parsed.path in ['/', '/dashboard']:
            self._serve_dashboard()
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != '/run':
            self._send_json(404, {"error": "Not found"})
            return

        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length).decode('utf-8')
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON"})
            return

        text = data.get('text', 'Hello A18')
        source = data.get('source', 'http_api')
        comm_id = data.get('comm_id') or str(uuid.uuid4())
        expected_sha = hashlib.sha256(text.encode('utf-8')).hexdigest()

        comm_payload = {
            "comm_id": comm_id,
            "source": source,
            "text": text,
        }

        wf = GoldenWorkflow()
        result = wf.run(
            comm_payload=comm_payload,
            verification_policy="checksum_match",
            verification_kwargs={"expected_sha256": expected_sha},
        )
        save_result(result)

        self._send_json(200, {
            "comm_id": comm_id,
            "task_closed": result["task_closed"],
            "verification": result["verification"],
            "events_count": len(result["events"]),
        })

    def _serve_dashboard(self):
        """Простая HTML-страница с последними событиями."""
        events = EventRepository.get_recent(limit=10)
        logs = get_recent_logs(limit=5)

        event_rows = ""
        for ev in events:
            task_short = ev.payload.get('task_id', '')[:8] if ev.payload else ''
            event_rows += "<tr><td>" + ev.event_type + "</td><td>" + ev.occurred_at + "</td><td>" + ev.correlation_id[:8] + "...</td><td>" + task_short + "</td></tr>"

        log_rows = ""
        for log in logs:
            corr_short = log.get('correlation_id', '')[:8] if log.get('correlation_id') else ''
            log_rows += "<tr><td>" + log['timestamp'] + "</td><td>" + log['event_type'] + "</td><td>" + corr_short + "</td></tr>"

        html = "<!DOCTYPE html>"
        html += "<html><head><title>A18 Foundation Dashboard</title>"
        html += "<meta http-equiv='refresh' content='60'></head><body>"
        html += "<h1>A18 Foundation v0.1+</h1>"
        html += "<p>Status: <strong>ONLINE</strong> | Service: Golden Workflow</p>"
        html += "<h2>Последние события (из БД)</h2>"
        html += "<table border='1' cellpadding='5'><tr><th>Тип</th><th>Время</th><th>Correlation</th><th>Task</th></tr>"
        html += event_rows if event_rows else "<tr><td colspan='4'>Нет событий</td></tr>"
        html += "</table>"
        html += "<h2>Последние логи</h2>"
        html += "<table border='1' cellpadding='5'><tr><th>Время</th><th>Тип</th><th>Correlation</th></tr>"
        html += log_rows if log_rows else "<tr><td colspan='3'>Нет логов</td></tr>"
        html += "</table>"
        html += "<h2>Запустить Golden Workflow</h2>"
        html += "<input type='text' id='msg' placeholder='Введите текст...' size='40'> "
        html += "<button onclick='runWorkflow()'>Run</button>"
        html += "<p id='result'></p>"
        html += "<script>"
        html += "function runWorkflow() {"
        html += "  var text = document.getElementById('msg').value;"
        html += "  fetch('/run', {"
        html += "    method: 'POST',"
        html += "    headers: {'Content-Type': 'application/json'},"
        html += "    body: JSON.stringify({text: text})"
        html += "  }).then(r => r.json()).then(data => {"
        html += "    document.getElementById('result').innerText = JSON.stringify(data);"
        html += "    setTimeout(() => location.reload(), 1000);"
        html += "  }).catch(err => alert('Error: ' + err));"
        html += "}"
        html += "</script>"
        html += "<p><a href='/events'>JSON события</a> | <a href='/logs'>JSON логи</a> | <a href='/events/csv'>CSV события</a></p>"
        html += "</body></html>"
        self._send_html(html)


def run_server(port: int = 8766):
    init_db()
    server = HTTPServer(('0.0.0.0', port), A18Handler)
    print(f"A18 Golden Workflow API listening on port {port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
