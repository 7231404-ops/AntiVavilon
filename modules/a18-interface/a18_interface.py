#!/usr/bin/env python3
"""A18.Interface: local, auditable human-in-the-loop device bridge."""
from __future__ import annotations
import argparse, hashlib, html, json, os, secrets, sqlite3, subprocess, threading, time, urllib.parse
from dataclasses import asdict, dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

APP_VERSION = "0.2.0"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
VALID_MODES = {"manual", "assist", "auto_safe"}
AUTO_SAFE_ACTIONS = {"core_status", "core_health"}
MAX_TEXT = 20_000
SESSION_COOKIE = "A18_INTERFACE_SESSION"

@dataclass
class Action:
    id: int
    created_at: str
    kind: str
    payload: str
    risk: str
    status: str
    result: str | None
    exit_code: int | None
    stdout_sha256: str | None
    stderr_sha256: str | None
    request_id: str | None
    evidence_id: int | None
    verification: str | None


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="replace")).hexdigest()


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
            conn.executescript("""
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS interface_actions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    risk TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result TEXT,
                    exit_code INTEGER,
                    stdout_sha256 TEXT,
                    stderr_sha256 TEXT,
                    request_id TEXT,
                    evidence_id INTEGER,
                    verification TEXT
                );
                CREATE TABLE IF NOT EXISTS interface_policy_decisions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    request_id TEXT,
                    action_kind TEXT NOT NULL,
                    risk TEXT NOT NULL,
                    policy TEXT NOT NULL,
                    verdict TEXT NOT NULL,
                    reason TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS interface_evidence (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    action_id INTEGER NOT NULL,
                    evidence_type TEXT NOT NULL,
                    verdict TEXT NOT NULL,
                    sha256 TEXT,
                    details TEXT NOT NULL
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
            """)
            cols = {r[1] for r in conn.execute("PRAGMA table_info(interface_actions)").fetchall()}
            for name, sql in {
                "exit_code": "ALTER TABLE interface_actions ADD COLUMN exit_code INTEGER",
                "stdout_sha256": "ALTER TABLE interface_actions ADD COLUMN stdout_sha256 TEXT",
                "stderr_sha256": "ALTER TABLE interface_actions ADD COLUMN stderr_sha256 TEXT",
                "request_id": "ALTER TABLE interface_actions ADD COLUMN request_id TEXT",
                "evidence_id": "ALTER TABLE interface_actions ADD COLUMN evidence_id INTEGER",
                "verification": "ALTER TABLE interface_actions ADD COLUMN verification TEXT",
            }.items():
                if name not in cols:
                    conn.execute(sql)
            check = conn.execute("PRAGMA integrity_check").fetchone()[0]
            if check != "ok":
                raise RuntimeError(f"SQLite integrity_check failed: {check}")

    def setting(self, key: str) -> str:
        conn = self.connect()
        try:
            row = conn.execute("SELECT value FROM interface_settings WHERE key=?", (key,)).fetchone()
            return row["value"] if row else ""
        finally:
            conn.close()

    def set_setting(self, key: str, value: str) -> None:
        with self.lock, self.connect() as conn:
            conn.execute("""
                INSERT INTO interface_settings(key, value, updated_at) VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
            """, (key, value, utc_now()))
            self.event("setting_changed", {"key": key, "value": value}, conn)

    def event(self, event_type: str, details: dict[str, Any], conn: sqlite3.Connection | None = None) -> None:
        own_conn = conn is None
        target = conn or self.connect()
        target.execute("INSERT INTO interface_events(created_at, event_type, details) VALUES (?, ?, ?)",
                       (utc_now(), event_type, json.dumps(details, ensure_ascii=False, sort_keys=True)))
        if own_conn:
            target.commit(); target.close()

    def create_action(self, kind: str, payload: str, risk: str, request_id: str | None = None) -> Action:
        request_id = request_id or secrets.token_hex(12)
        with self.lock, self.connect() as conn:
            cur = conn.execute("""
                INSERT INTO interface_actions(created_at, kind, payload, risk, status, request_id)
                VALUES (?, ?, ?, ?, 'pending', ?)
            """, (utc_now(), kind, payload, risk, request_id))
            action_id = int(cur.lastrowid)
            self.event("action_created", {"id": action_id, "kind": kind, "risk": risk}, conn)
        return self.get_action(action_id)

    def get_action(self, action_id: int) -> Action:
        conn = self.connect()
        try:
            row = conn.execute("SELECT * FROM interface_actions WHERE id=?", (action_id,)).fetchone()
        finally:
            conn.close()
        if not row: raise KeyError(action_id)
        return Action(**dict(row))

    def list_evidence(self, action_id: int) -> list[dict[str, Any]]:
        conn = self.connect()
        try:
            rows = conn.execute("SELECT * FROM interface_evidence WHERE action_id=? ORDER BY id", (action_id,)).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def list_actions(self, limit: int = 30) -> list[Action]:
        conn = self.connect()
        try:
            rows = conn.execute("SELECT * FROM interface_actions ORDER BY id DESC LIMIT ?",
                                (max(1, min(limit, 100)),)).fetchall()
        finally:
            conn.close()
        return [Action(**dict(row)) for row in rows]

    def transition(self, action_id: int, status: str, result: str = "", exit_code: int | None = None,
                   stdout_sha256: str | None = None, stderr_sha256: str | None = None,
                   verification: str | None = None, evidence_id: int | None = None) -> Action:
        allowed = {"pending": {"approved", "cancelled"}, "approved": {"done", "failed"}}
        with self.lock, self.connect() as conn:
            current = conn.execute("SELECT status FROM interface_actions WHERE id=?", (action_id,)).fetchone()
            if not current: raise KeyError(action_id)
            previous = current["status"]
            if status not in allowed.get(previous, set()):
                raise ValueError(f"invalid transition {previous} -> {status}")
            cur = conn.execute("""
                UPDATE interface_actions
                SET status=?, result=?, exit_code=?, stdout_sha256=?, stderr_sha256=?, verification=?, evidence_id=?
                WHERE id=? AND status=?
            """, (status, result[:MAX_TEXT], exit_code, stdout_sha256, stderr_sha256, verification, evidence_id, action_id, previous))
            if cur.rowcount != 1:
                raise ValueError("state changed concurrently")
            self.event("action_transition", {
                "id": action_id, "previous_status": previous, "status": status,
                "exit_code": exit_code, "stdout_sha256": stdout_sha256, "stderr_sha256": stderr_sha256,
            }, conn)
        return self.get_action(action_id)

    def add_evidence(self, action_id: int, evidence_type: str, verdict: str, sha256: str | None, details: dict[str, Any]) -> int:
        with self.lock, self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO interface_evidence(created_at, action_id, evidence_type, verdict, sha256, details) VALUES (?, ?, ?, ?, ?, ?)",
                (utc_now(), action_id, evidence_type, verdict, sha256, json.dumps(details, ensure_ascii=False, sort_keys=True))
            )
            evidence_id = int(cur.lastrowid)
            self.event("evidence_created", {"id": evidence_id, "action_id": action_id, "verdict": verdict}, conn)
            return evidence_id

    def approve_atomically(self, action_id: int) -> Action:
        with self.lock, self.connect() as conn:
            cur = conn.execute("UPDATE interface_actions SET status='approved' WHERE id=? AND status='pending'", (action_id,))
            if cur.rowcount != 1:
                row = conn.execute("SELECT status FROM interface_actions WHERE id=?", (action_id,)).fetchone()
                if not row: raise KeyError(action_id)
                raise ValueError(f"only pending actions can be approved (current={row['status']})")
            self.event("action_transition", {"id": action_id, "previous_status": "pending", "status": "approved"}, conn)
        return self.get_action(action_id)


class Executor:
    def __init__(self, project_root: Path): self.project_root = project_root

    @staticmethod
    def _run(args: list[str], timeout: int = 20) -> tuple[str, int, str, str]:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False,
                              env={**os.environ, "PYTHONUNBUFFERED": "1"})
        stdout, stderr = proc.stdout or "", proc.stderr or ""
        output = (stdout + stderr).strip()
        if proc.returncode != 0:
            raise RuntimeError(output or f"exit_code={proc.returncode}")
        return output or "OK", proc.returncode, stdout, stderr

    def execute(self, action: Action) -> tuple[str, int, str, str]:
        if action.kind == "clipboard":
            if len(action.payload) > MAX_TEXT: raise ValueError("text too long")
            return self._run(["termux-clipboard-set", action.payload])
        if action.kind == "speak":
            if len(action.payload) > 2_000: raise ValueError("speech text too long")
            return self._run(["termux-tts-speak", action.payload])
        if action.kind == "open_url":
            parsed = urllib.parse.urlparse(action.payload)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc: raise ValueError("only http/https URLs are allowed")
            return self._run(["termux-open-url", action.payload])
        core = self.project_root / "a18"
        if action.kind == "core_status": return self._run([str(core), "status"])
        if action.kind == "core_health": return self._run([str(core), "health"])
        if action.kind == "sam_audit": return self._run([str(core), "sam", "audit"], timeout=40)
        raise ValueError(f"action is not allowlisted: {action.kind}")


class Bridge:
    def __init__(self, store: Store, executor: Executor): self.store, self.executor = store, executor
    def health(self) -> dict[str, Any]:
        return {"ok": True, "service": "A18.Interface", "version": APP_VERSION,
                "mode": self.store.setting("mode"), "kill_switch": self.store.setting("kill_switch") == "1",
                "db": str(self.store.db_path)}
    def propose(self, kind: str, payload: str = "", request_id: str | None = None) -> Action:
        rules = {"clipboard":"medium","speak":"medium","open_url":"medium","core_status":"low","core_health":"low","sam_audit":"low"}
        if kind not in rules: raise ValueError("unknown or forbidden action")
        if len(payload) > MAX_TEXT: raise ValueError("payload too long")
        policy = {"low": "ALLOW_CHECKS", "medium": "HUMAN_APPROVAL"}[rules[kind]]
        request_id = request_id or secrets.token_hex(12)
        with self.store.lock, self.store.connect() as conn:
            conn.execute(
                "INSERT INTO interface_policy_decisions(created_at, request_id, action_kind, risk, policy, verdict, reason) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (utc_now(), request_id, kind, rules[kind], policy, "ALLOW", "allowlisted action; execution remains subject to mode/kill-switch")
            )
            self.store.event("policy_evaluated", {"kind": kind, "risk": rules[kind], "policy": policy, "verdict": "ALLOW", "request_id": request_id}, conn)
        action = self.store.create_action(kind, payload, rules[kind], request_id)
        if self.store.setting("mode") == "auto_safe" and kind in AUTO_SAFE_ACTIONS and self.store.setting("kill_switch") != "1":
            return self.approve(action.id)
        return action
    def approve(self, action_id: int) -> Action:
        if self.store.setting("kill_switch") == "1": raise RuntimeError("kill switch is active")
        action = self.store.approve_atomically(action_id)
        try:
            result, exit_code, stdout, stderr = self.executor.execute(action)
            out_hash, err_hash = sha256_text(stdout), sha256_text(stderr)
            evidence_id = self.store.add_evidence(action_id, "execution", "VERIFIED", out_hash, {
                "exit_code": exit_code, "stdout_sha256": out_hash, "stderr_sha256": err_hash,
                "request_id": action.request_id
            })
            return self.store.transition(action_id, "done", result, exit_code, out_hash, err_hash, "VERIFIED", evidence_id)
        except Exception as exc:
            message = str(exc)
            evidence_id = self.store.add_evidence(action_id, "execution", "REJECTED", None, {
                "error": message, "request_id": action.request_id
            })
            return self.store.transition(action_id, "failed", message, None, None, None, "REJECTED", evidence_id)
    def cancel(self, action_id: int) -> Action:
        return self.store.transition(action_id, "cancelled", "Отменено человеком")


def load_ui() -> str:
    return (Path(__file__).with_name("static") / "index.html").read_text(encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    server_version = "A18Interface/0.2"
    @property
    def app(self) -> "A18Server": return self.server  # type: ignore[return-value]
    def log_message(self, fmt: str, *args: Any) -> None:
        self.app.bridge.store.event("http", {"client": self.client_address[0], "message": fmt % args})
    def _json(self, status: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False).encode(); self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
    def _body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length > 100_000: raise ValueError("request too large")
        raw = self.rfile.read(length); data = json.loads(raw or b"{}")
        if not isinstance(data, dict): raise ValueError("JSON object required")
        return data
    def _authorized(self) -> bool:
        cookie = self.headers.get("Cookie", "")
        session = next((v.strip() for part in cookie.split(";") if part.strip().startswith(SESSION_COOKIE + "=") for v in [part.split("=",1)[1]]), "")
        header = self.headers.get("X-A18-Token", "")
        return bool(session) and secrets.compare_digest(session, self.app.token) or bool(header) and secrets.compare_digest(header, self.app.token)
    def _set_session_cookie(self) -> None:
        self.send_header("Set-Cookie", f"{SESSION_COOKIE}={self.app.token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=86400")
    def do_GET(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        if path == "/":
            body = load_ui().encode(); self.send_response(HTTPStatus.OK); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.send_header("X-Frame-Options", "DENY"); self._set_session_cookie(); self.end_headers(); self.wfile.write(body); return
        if not self._authorized(): self._json(HTTPStatus.FORBIDDEN, {"error":"forbidden"}); return
        if path == "/api/health": self._json(HTTPStatus.OK, self.app.bridge.health()); return
        if path == "/api/actions": self._json(HTTPStatus.OK, {"actions":[asdict(x) for x in self.app.bridge.store.list_actions()]}); return
        if path == "/api/evidence":
            action_id = int(urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("action_id", [0])[0])
            self._json(HTTPStatus.OK, {"evidence": self.app.bridge.store.list_evidence(action_id)}); return
        self._json(HTTPStatus.NOT_FOUND, {"error":"not found"})
    def do_POST(self) -> None:
        if not self._authorized(): self._json(HTTPStatus.FORBIDDEN, {"error":"forbidden"}); return
        path = urllib.parse.urlparse(self.path).path
        try:
            data = self._body()
            if path == "/api/actions":
                request_id = self.headers.get("X-A18-Request-ID") or secrets.token_hex(12)
                self._json(HTTPStatus.CREATED, asdict(self.app.bridge.propose(str(data.get("kind","")), str(data.get("payload","")), request_id))); return
            if path == "/api/approve": self._json(HTTPStatus.OK, asdict(self.app.bridge.approve(int(data["id"])))); return
            if path == "/api/cancel": self._json(HTTPStatus.OK, asdict(self.app.bridge.cancel(int(data["id"])))); return
            if path == "/api/mode":
                mode = str(data.get("mode",""));
                if mode not in VALID_MODES: raise ValueError("invalid mode")
                self.app.bridge.store.set_setting("mode", mode); self._json(HTTPStatus.OK, self.app.bridge.health()); return
            if path == "/api/kill":
                self.app.bridge.store.set_setting("kill_switch", "1" if bool(data.get("active", True)) else "0"); self._json(HTTPStatus.OK, self.app.bridge.health()); return
            self._json(HTTPStatus.NOT_FOUND, {"error":"not found"})
        except KeyError as exc: self._json(HTTPStatus.NOT_FOUND, {"error":f"missing: {exc}"})
        except (ValueError, RuntimeError) as exc: self._json(HTTPStatus.BAD_REQUEST, {"error":str(exc)})
        except Exception:
            self.app.bridge.store.event("http_error", {"path":path})
            self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error":"internal error; details written to audit log"})


class A18Server(ThreadingHTTPServer):
    def __init__(self, address: tuple[str,int], bridge: Bridge, token: str): super().__init__(address, Handler); self.bridge, self.token = bridge, token


def token_for(runtime: Path) -> str:
    runtime.mkdir(parents=True, exist_ok=True); token_path = runtime / "a18_interface.token"
    if token_path.exists(): return token_path.read_text(encoding="utf-8").strip()
    token = secrets.token_urlsafe(32); token_path.write_text(token + "\n", encoding="utf-8"); token_path.chmod(0o600); return token


def main() -> None:
    home = Path.home(); parser = argparse.ArgumentParser(); parser.add_argument("--host", default=DEFAULT_HOST); parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--db", type=Path, default=Path(os.environ.get("A18_DB_PATH", home / "AntiVavilon" / "data" / "mustang_depot.db")))
    parser.add_argument("--project", type=Path, default=Path(os.environ.get("A18_PROJECT_ROOT", home / "AntiVavilon")))
    parser.add_argument("--runtime", type=Path, default=Path(os.environ.get("A18_INTERFACE_RUNTIME", home / "AntiVavilon" / "runtime" / "a18-interface")))
    args = parser.parse_args()
    if args.host not in {"127.0.0.1","::1","localhost"}: raise SystemExit("A18.Interface must bind to localhost")
    store = Store(args.db); bridge = Bridge(store, Executor(args.project)); token = token_for(args.runtime)
    store.event("service_start", {"version":APP_VERSION,"host":args.host,"port":args.port}); server=A18Server((args.host,args.port),bridge,token)
    print(f"A18.Interface {APP_VERSION}: http://{args.host}:{args.port}"); server.serve_forever()
if __name__ == "__main__": main()
