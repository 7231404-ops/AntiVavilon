import json, pathlib, time, os
from http.server import SimpleHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
PUBLIC_DIR = "/data/data/com.termux/files/home/AntiVavilon/dashboard"
LOG_PATH = "/data/data/com.termux/files/home/AntiVavilon/data/a18_dashboard_mesh_events.jsonl"
MESH_PATH = "/data/data/com.termux/files/home/AntiVavilon/MESH-v2.0.json"
START = time.time()
pathlib.Path(LOG_PATH).parent.mkdir(parents=True, exist_ok=True)

def get_mesh():
    try:
        return json.loads(pathlib.Path(MESH_PATH).read_text())
    except:
        return {"version":"v4.2-health"}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def do_POST(self):
        if self.path == "/mesh/event":
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode() if length else "{}"
            try:
                data = json.loads(body)
                with open(LOG_PATH, "a") as f:
                    f.write(json.dumps({"received_at": time.time(), **data}) + "\n")
                print(f"[MESH DASHBOARD v3] {data.get('type')}")
            except Exception as e:
                print(f"MESH err 3000 {e}")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true,"node":"a18_dashboard"}')
            return
        self.send_error(404)

    def do_GET(self):
        if self.path.startswith("/mesh/health"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            info = {
                "node": "a18_dashboard",
                "port": 3000,
                "mesh": "v4.2-health",
                "status": "UP",
                "dashboard": "A18.SYSTEMS Control Center",
                "uptime_sec": int(time.time()-START),
                "pid": os.getpid(),
                "ts": time.time(),
                "runsv": True
            }
            self.wfile.write(json.dumps(info).encode())
            return
        if self.path.startswith("/mesh/nodes"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            mesh = get_mesh()
            self.wfile.write(json.dumps({
                "node":"a18_dashboard",
                "port":3000,
                "mesh":"v4.2-health",
                "status":"UP",
                "dashboard":"A18.SYSTEMS Control Center",
                "version": mesh.get("version"),
                "uptime": int(time.time()-START)
            }).encode())
            return
        if self.path.startswith("/mesh/events"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            p = pathlib.Path(LOG_PATH)
            ev = []
            if p.exists():
                try:
                    ev = [json.loads(l) for l in p.read_text().splitlines()[-20:]]
                except:
                    pass
            self.wfile.write(json.dumps(ev).encode())
            return
        return super().do_GET()

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

print(f"A18 Dashboard MESH v4.2-health on 3000 serving {PUBLIC_DIR}")
ThreadedHTTPServer(("127.0.0.1", 3000), Handler).serve_forever()
