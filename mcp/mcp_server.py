#!/usr/bin/env python3
import json
import sqlite3
import subprocess
import os
from http.server import HTTPServer, BaseHTTPRequestHandler

DB_PATH = os.path.expanduser("~/AntiVavilon/antivavilon.db")
RENDER_BIN = os.path.expanduser("~/AntiVavilon/bin/render-tracks")
SVG_PATH = os.path.expanduser("~/AntiVavilon/station_map.svg")

def check_token(auth_header):
    if not auth_header or not auth_header.startswith("Bearer "):
        return False
    token = auth_header.split(" ", 1)[1].strip()
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT status FROM slave_nodes WHERE license_token = ?", (token,))
        row = cur.fetchone()
        conn.close()
        return row and row[0] == 'ACTIVE'
    except Exception:
        return False

def tool_get_station_status(params):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    query = """
        SELECT s.track_number, s.status, s.capacity_wagons, w.wagon_number, w.cargo_type, (w.weight_netto + w.weight_tara)
        FROM track_segments s
        LEFT JOIN wagons w ON s.segment_id = w.current_segment_id
    """
    cur.execute(query)
    rows = cur.fetchall()
    conn.close()
    
    tracks = {}
    for tname, status, cap, wnum, cargo, gross in rows:
        if tname not in tracks:
            tracks[tname] = {"status": status, "capacity": cap, "wagons": []}
        if wnum:
            tracks[tname]["wagons"].append({
                "number": wnum,
                "cargo": cargo,
                "gross_tonnes": gross
            })
    return {"station": "КОСТАНАЙ", "tracks": tracks}

def tool_render_tracks_svg():
    # Вызываем ранее проверенный рендерер
    if os.path.exists(RENDER_BIN):
        subprocess.run([RENDER_BIN], check=True)
    if os.path.exists(SVG_PATH):
        with open(SVG_PATH, "r", encoding="utf-8") as f:
            return {"svg_content": f.read()}
    return {"error": "SVG file not found"}

class MCPHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        auth_header = self.headers.get("Authorization")
        if not check_token(auth_header):
            self.send_response(401)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Unauthorized: Invalid or inactive Slave Token"}).encode("utf-8"))
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")
        try:
            req = json.loads(body)
            method = req.get("method")
            params = req.get("params", {})
            req_id = req.get("id")

            result = None
            if method == "tools/list":
                with open(os.path.expanduser("~/AntiVavilon/mcp/.well-known/mcp.json"), "r") as f:
                    result = json.load(f)["tools"]
            elif method == "tools/call":
                tname = params.get("name")
                targs = params.get("arguments", {})
                if tname == "get_station_status":
                    result = tool_get_station_status(targs)
                elif tname == "render_tracks_svg":
                    result = tool_render_tracks_svg()
                else:
                    raise ValueError(f"Unknown tool: {tname}")
            else:
                raise ValueError(f"Unsupported method: {method}")

            resp = {"jsonrpc": "2.0", "id": req_id, "result": result}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(resp, ensure_ascii=False).encode("utf-8"))

        except Exception as e:
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"jsonrpc": "2.0", "error": str(e)}).encode("utf-8"))

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 9005), MCPHandler)
    print("AntiVavilon MCP Server listening on http://127.0.0.1:9005")
    server.serve_forever()
