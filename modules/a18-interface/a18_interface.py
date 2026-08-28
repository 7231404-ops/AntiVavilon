#!/usr/bin/env python3
"""A18.Interface: local, auditable human-in-the-loop device bridge."""

from __future__ import annotations

import argparse
import html
import json
import os
import secrets
import sqlite3
import subprocess
import threading
import time
import urllib.parse
from dataclasses import asdict, dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

# Allow standalone execution from runit / absolute script path.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

import sys

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from modules.a18_rag_radar.pilot_rag_service import get_pilot_status


APP_VERSION = "0.1.0"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8766
VALID_MODES = {"manual", "assist", "auto_safe"}
AUTO_SAFE_ACTIONS = {"core_status", "core_health"}
MAX_TEXT = 20_000


@dataclass
class Action:
    id: int
    created_at: str
    kind: str
    payload: str
    risk: str
    status: str
    result: str | None


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


class Store:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self._migrate()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def _migrate(self) -> None:
        with self.lock, self.connect() as conn:
            conn.executescript(
                """
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS interface_actions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    risk TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result TEXT
                );
                CREATE TABLE IF NOT EXISTS interface_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    details TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS interface_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                INSERT OR IGNORE INTO interface_settings(key, value, updated_at)
                VALUES ('mode', 'manual', CURRENT_TIMESTAMP);
                INSERT OR IGNORE INTO interface_settings(key, value, updated_at)
                VALUES ('kill_switch', '0', CURRENT_TIMESTAMP);
                """
            )
            check = conn.execute("PRAGMA integrity_check").fetchone()[0]
            if check != "ok":
                raise RuntimeError(f"SQLite integrity_check failed: {check}")

    def setting(self, key: str) -> str:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT value FROM interface_settings WHERE key=?", (key,)
            ).fetchone()
        return row["value"] if row else ""

    def set_setting(self, key: str, value: str) -> None:
        with self.lock, self.connect() as conn:
            conn.execute(
                """
                INSERT INTO interface_settings(key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value=excluded.value,
                    updated_at=excluded.updated_at
                """,
                (key, value, utc_now()),
            )
            self.event("setting_changed", {"key": key, "value": value}, conn)

    def event(
        self,
        event_type: str,
        details: dict[str, Any],
        conn: sqlite3.Connection | None = None,
    ) -> None:
        own_conn = conn is None
        target = conn or self.connect()
        target.execute(
            """
            INSERT INTO interface_events(created_at, event_type, details)
            VALUES (?, ?, ?)
            """,
            (utc_now(), event_type, json.dumps(details, ensure_ascii=False)),
        )
        if own_conn:
            target.commit()
            target.close()

    def create_action(self, kind: str, payload: str, risk: str) -> Action:
        with self.lock, self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO interface_actions
                    (created_at, kind, payload, risk, status)
                VALUES (?, ?, ?, ?, 'pending')
                """,
                (utc_now(), kind, payload, risk),
            )
            action_id = int(cur.lastrowid)
            self.event(
                "action_created",
                {"id": action_id, "kind": kind, "risk": risk},
                conn,
            )
        return self.get_action(action_id)

    def get_action(self, action_id: int) -> Action:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM interface_actions WHERE id=?", (action_id,)
            ).fetchone()
        if not row:
            raise KeyError(action_id)
        return Action(**dict(row))

    def list_actions(self, limit: int = 30) -> list[Action]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM interface_actions
                ORDER BY id DESC LIMIT ?
                """,
                (max(1, min(limit, 100)),),
            ).fetchall()
        return [Action(**dict(row)) for row in rows]

    def transition(self, action_id: int, status: str, result: str = "") -> Action:
        with self.lock, self.connect() as conn:
            current = conn.execute(
                "SELECT status FROM interface_actions WHERE id=?", (action_id,)
            ).fetchone()
            if not current:
                raise KeyError(action_id)
            allowed = {
                "pending": {"approved", "cancelled"},
                "approved": {"done", "failed"},
            }
            if status not in allowed.get(current["status"], set()):
                raise ValueError(
                    f"invalid transition {current['status']} -> {status}"
                )
            conn.execute(
                """
                UPDATE interface_actions
                SET status=?, result=? WHERE id=?
                """,
                (status, result[:MAX_TEXT], action_id),
            )
            self.event(
                "action_transition",
                {"id": action_id, "status": status},
                conn,
            )
        return self.get_action(action_id)


class Executor:
    """Execute a deliberately small action allowlist."""

    def __init__(self, project_root: Path):
        self.project_root = project_root

    @staticmethod
    def _run(args: list[str], timeout: int = 20) -> str:
        proc = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            env={**os.environ, "PYTHONUNBUFFERED": "1"},
        )
        output = (proc.stdout + proc.stderr).strip()
        if proc.returncode != 0:
            raise RuntimeError(output or f"exit_code={proc.returncode}")
        return output or "OK"

    def execute(self, action: Action) -> str:
        if action.kind == "clipboard":
            if len(action.payload) > MAX_TEXT:
                raise ValueError("text too long")
            return self._run(["termux-clipboard-set", action.payload])

        if action.kind == "speak":
            if len(action.payload) > 2_000:
                raise ValueError("speech text too long")
            return self._run(["termux-tts-speak", action.payload])

        if action.kind == "open_url":
            parsed = urllib.parse.urlparse(action.payload)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError("only http/https URLs are allowed")
            return self._run(["termux-open-url", action.payload])

        core = self.project_root / "a18"
        if action.kind == "core_status":
            return self._run([str(core), "status"])
        if action.kind == "core_health":
            return self._run([str(core), "health"])
        if action.kind == "sam_audit":
            return self._run([str(core), "sam", "audit"], timeout=40)

        raise ValueError(f"action is not allowlisted: {action.kind}")


class Bridge:
    def __init__(self, store: Store, executor: Executor):
        self.store = store
        self.executor = executor

    def health(self) -> dict[str, Any]:
        return {
            "ok": True,
            "service": "A18.Interface",
            "version": APP_VERSION,
            "mode": self.store.setting("mode"),
            "kill_switch": self.store.setting("kill_switch") == "1",
            "db": str(self.store.db_path),
        }

    def propose(self, kind: str, payload: str = "") -> Action:
        rules = {
            "clipboard": "medium",
            "speak": "medium",
            "open_url": "medium",
            "core_status": "low",
            "core_health": "low",
            "sam_audit": "low",
        }
        if kind not in rules:
            raise ValueError("unknown or forbidden action")
        if len(payload) > MAX_TEXT:
            raise ValueError("payload too long")
        action = self.store.create_action(kind, payload, rules[kind])
        mode = self.store.setting("mode")
        if (
            mode == "auto_safe"
            and kind in AUTO_SAFE_ACTIONS
            and self.store.setting("kill_switch") != "1"
        ):
            return self.approve(action.id)
        return action

    def approve(self, action_id: int) -> Action:
        if self.store.setting("kill_switch") == "1":
            raise RuntimeError("kill switch is active")
        action = self.store.get_action(action_id)
        if action.status != "pending":
            raise ValueError("only pending actions can be approved")
        action = self.store.transition(action_id, "approved")
        try:
            result = self.executor.execute(action)
            return self.store.transition(action_id, "done", result)
        except Exception as exc:
            return self.store.transition(action_id, "failed", str(exc))

    def cancel(self, action_id: int) -> Action:
        return self.store.transition(action_id, "cancelled", "Отменено человеком")


def load_ui() -> str:
    path = Path(__file__).with_name("static") / "index.html"
    return path.read_text(encoding="utf-8")



    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'X-Requested-With, Content-Type, Accept, Authorization, X-A18-Token')
        self.end_headers()

class Handler(BaseHTTPRequestHandler):
    server_version = "A18Interface/0.1"

    @property
    def app(self) -> "A18Server":
        return self.server  # type: ignore[return-value]

    def log_message(self, fmt: str, *args: Any) -> None:
        self.app.bridge.store.event(
            "http",
            {"client": self.client_address[0], "message": fmt % args},
        )

    def _json(self, status: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length > 100_000:
            raise ValueError("request too large")
        raw = self.rfile.read(length)
        return json.loads(raw or b"{}")

    def _authorized(self) -> bool:
        return secrets.compare_digest(
            self.headers.get("X-A18-Token", ""), self.app.token
        )

    def do_GET(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        if path == "/":
            body = load_ui().replace(
                "__A18_TOKEN__", html.escape(self.app.token, quote=True)
            ).encode()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/health":
            self._json(HTTPStatus.OK, self.app.bridge.health())
            return
        if path == "/api/rag/pilot":
            self._json(HTTPStatus.OK, get_pilot_status())
            return
        if path == "/api/actions":
            actions = [
                asdict(item) for item in self.app.bridge.store.list_actions()
            ]
            self._json(HTTPStatus.OK, {"actions": actions})
            return
        self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def do_POST(self) -> None:
        if not self._authorized():
            self._json(HTTPStatus.FORBIDDEN, {"error": "forbidden"})
            return
        path = urllib.parse.urlparse(self.path).path
        try:
            data = self._body()
            if path == "/api/actions":
                action = self.app.bridge.propose(
                    str(data.get("kind", "")), str(data.get("payload", ""))
                )
                self._json(HTTPStatus.CREATED, asdict(action))
                return
            if path == "/api/approve":
                action = self.app.bridge.approve(int(data["id"]))
                self._json(HTTPStatus.OK, asdict(action))
                return
            if path == "/api/cancel":
                action = self.app.bridge.cancel(int(data["id"]))
                self._json(HTTPStatus.OK, asdict(action))
                return
            if path == "/api/mode":
                mode = str(data.get("mode", ""))
                if mode not in VALID_MODES:
                    raise ValueError("invalid mode")
                self.app.bridge.store.set_setting("mode", mode)
                self._json(HTTPStatus.OK, self.app.bridge.health())
                return
            if path == "/api/kill":
                active = bool(data.get("active", True))
                self.app.bridge.store.set_setting(
                    "kill_switch", "1" if active else "0"
                )
                self._json(HTTPStatus.OK, self.app.bridge.health())
                return
            self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})
        except KeyError as exc:
            self._json(HTTPStatus.NOT_FOUND, {"error": f"missing: {exc}"})
        except (ValueError, RuntimeError) as exc:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception:
            self._json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"error": "internal error; details written to audit log"},
            )


class A18Server(ThreadingHTTPServer):
    allow_reuse_address = True
    def __init__(
        self,
        address: tuple[str, int],
        bridge: Bridge,
        token: str,
    ):
        super().__init__(address, Handler)
        self.bridge = bridge
        self.token = token


def token_for(runtime: Path) -> str:
    runtime.mkdir(parents=True, exist_ok=True)
    token_path = runtime / "a18_interface.token"
    if token_path.exists():
        return token_path.read_text(encoding="utf-8").strip()
    token = secrets.token_urlsafe(32)
    token_path.write_text(token + "\n", encoding="utf-8")
    token_path.chmod(0o600)
    return token


def main() -> None:
    home = Path.home()
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument(
        "--db",
        type=Path,
        default=Path(
            os.environ.get(
                "A18_DB_PATH",
                home / "AntiVavilon" / "data" / "mustang_depot.db",
            )
        ),
    )
    parser.add_argument(
        "--project",
        type=Path,
        default=Path(os.environ.get("A18_PROJECT_ROOT", home / "AntiVavilon")),
    )
    parser.add_argument(
        "--runtime",
        type=Path,
        default=Path(
            os.environ.get(
                "A18_INTERFACE_RUNTIME",
                home / "AntiVavilon" / "runtime" / "a18-interface",
            )
        ),
    )
    args = parser.parse_args()
    if args.host not in {"127.0.0.1", "::1", "localhost"}:
        raise SystemExit("A18.Interface must bind to localhost")

    store = Store(args.db)
    bridge = Bridge(store, Executor(args.project))
    token = token_for(args.runtime)
    store.event(
        "service_start",
        {"version": APP_VERSION, "host": args.host, "port": args.port},
    )
    server = A18Server((args.host, args.port), bridge, token)
    print(f"A18.Interface {APP_VERSION}: http://{args.host}:{args.port}")
    server.serve_forever()



    return response

if __name__ == "__main__":
    main()
