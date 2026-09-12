import http.server, os, json, time, urllib.parse, urllib.request, urllib.error, sqlite3
from pathlib import Path
BASE_DIR = Path.home() / "AntiVavilon"
MEDIA_DIR = BASE_DIR / "media" / "radio"
DB_PATH = BASE_DIR / "antivavilon.db"
START_TIME = time.time()

def check_balance(token):
    try:
        with sqlite3.connect(DB_PATH, timeout=3) as conn:
            row=conn.execute("SELECT balance_usd,is_active FROM clients WHERE token=?",(token,)).fetchone()
            if not row: return False, "Invalid token"
            bal,act=row
            if not act: return False, "Token banned"
            if bal<=0: return False, "Insufficient balance"
            return True, bal
    except Exception as e:
        return True, 0 # не блокируем на ошибке БД

def proxy_to_gateway(full_path, method="GET", body=None, req_headers=None):
    # предпроверка баланса для экономии апстрима
    if req_headers and "Authorization" in req_headers:
        auth=req_headers["Authorization"]
        if auth.startswith("Bearer "):
            tok=auth.replace("Bearer ","").strip()
            ok,msg=check_balance(tok)
            if not ok:
                return 402, json.dumps({"error":msg,"buy":"@A18SalesBot /buy"}).encode(), {"Content-Type":"application/json"}
    url = f"http://127.0.0.1:9005{full_path}"
    h={}
    if req_headers:
        for k in ["Authorization","Content-Type"]:
            if k in req_headers: h[k]=req_headers[k]
    req = urllib.request.Request(url, data=body, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)
    except Exception as e:
        return 502, json.dumps({"error":f"proxy fail {e}","url":url}).encode(), {"Content-Type":"application/json"}

class HubHandler(http.server.SimpleHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin","*")
        self.send_header("Access-Control-Allow-Methods","GET,POST,OPTIONS")
        self.send_header("Access-Control-Allow-Headers","Authorization,Content-Type")
        self.end_headers()
    def do_GET(self):
        p = urllib.parse.urlparse(self.path).path
        if p.startswith("/v1/"):
            status,data,hdrs = proxy_to_gateway(self.path, "GET", None, dict(self.headers))
            self.send_response(status)
            self.send_header("Content-Type", hdrs.get("Content-Type","application/json"))
            self.send_header("Access-Control-Allow-Origin","*")
            self.end_headers()
            self.wfile.write(data); return
        if p == "/api/status":
            try: plist=len([f for f in os.listdir(MEDIA_DIR) if f.endswith(".mp3")])
            except: plist=0
            pub=""
            try: pub=(BASE_DIR/"CURRENT_PUBLIC_URL.txt").read_text().strip()
            except: pub=""
            # проверка gateway
            gw_online=False
            try:
                urllib.request.urlopen("http://127.0.0.1:9005/api/status", timeout=2)
                gw_online=True
            except: gw_online=False
            data={"hub_pid":os.getpid(),"uptime":int(time.time()-START_TIME),"tracks":plist,"gateway_9005_online":gw_online,"status":"GOLD v6 TCH-20 LINKED","public_url":pub,"rate":"0.008/1k"}
            self.send_response(200)
            self.send_header("Content-Type","application/json")
            self.send_header("Access-Control-Allow-Origin","*")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode()); return
        if p == "/api/playlist":
            try: files=sorted([f for f in os.listdir(MEDIA_DIR) if f.endswith(".mp3")])
            except: files=[]
            self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers()
            self.wfile.write(json.dumps(files).encode()); return
        if p.startswith("/media/radio/"):
            fname = urllib.parse.urlparse(self.path).path[len("/media/radio/"):]
            fpath = MEDIA_DIR / os.path.basename(urllib.parse.unquote(fname))
            if not fpath.exists(): self.send_error(404); return
            self.send_response(200); self.send_header("Content-Type","audio/mpeg"); self.send_header("Content-Length", str(fpath.stat().st_size)); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers()
            with open(fpath,'rb') as fh: self.wfile.write(fh.read()); return
        if p in ["/","/index.html"]:
            idx = BASE_DIR / "public" / "index.html"
            if idx.exists():
                self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers()
                self.wfile.write(idx.read_bytes()); return
        return http.server.SimpleHTTPRequestHandler.do_GET(self)
    def do_POST(self):
        p = urllib.parse.urlparse(self.path).path
        if p.startswith("/v1/"):
            length = int(self.headers.get('Content-Length',0))
            body = self.rfile.read(length) if length>0 else None
            status,data,hdrs = proxy_to_gateway(self.path, "POST", body, dict(self.headers))
            self.send_response(status); self.send_header("Content-Type", hdrs.get("Content-Type","application/json")); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers()
            self.wfile.write(data); return
        self.send_error(404)

def run_hub(port=8888):
    os.chdir(BASE_DIR)
    print(f"PUBLIC HUB GOLD v6 + /v1 proxy -> 9005 on {port} rate 0.008")
    http.server.HTTPServer(("0.0.0.0",port), HubHandler).serve_forever()
if __name__=="__main__": run_hub()
