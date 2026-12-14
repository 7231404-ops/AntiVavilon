#!/data/data/com.termux/files/usr/bin/python3
import time, json, pathlib, subprocess, datetime, sys
import requests

# Только реально присутствующие сервисы runsv в Termux
NODES = {
    8000: "radio-8000"
}

PROD_FILE = pathlib.Path("/data/data/com.termux/files/home/AntiVavilon/PROD.txt")
LOG = pathlib.Path("/data/data/com.termux/files/home/AntiVavilon/data/mesh_v4_watchdog.jsonl")

def check(port):
    try:
        r = requests.get(f"http://127.0.0.1:{port}/", timeout=2)
        return {"status": "ok"} if r.status_code in (200, 302, 404) else None
    except:
        return None

while True:
    ts = datetime.datetime.now().isoformat()
    for port, svc in NODES.items():
        h = check(port)
        if not h:
            subprocess.call(["sv", "restart", svc])
            try:
                with open(PROD_FILE, "a") as f:
                    f.write(f"WATCHDOG RESTART {svc} {port} {ts}\n")
            except: pass
    time.sleep(30)
