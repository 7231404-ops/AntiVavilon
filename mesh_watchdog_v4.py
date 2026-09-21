#!/data/data/com.termux/files/usr/bin/python3
import time, json, pathlib, subprocess, datetime, sys
sys.path.insert(0, "/data/data/com.termux/files/usr/lib/python3.11/site-packages")
import requests
NODES = {8002:"lysenko-8002",8088:"tubeteika-8088",1517:"utopia-1517",3000:"dashboard-3000"}
MESH_FILE = pathlib.Path("/data/data/com.termux/files/home/AntiVavilon/MESH-v2.0.json")
PROD_FILE = pathlib.Path("/data/data/com.termux/files/home/AntiVavilon/PROD.txt")
LOG = pathlib.Path("/data/data/com.termux/files/home/AntiVavilon/data/mesh_v4_watchdog.jsonl")
def check(port):
    try:
        r = requests.get(f"http://127.0.0.1:{port}/mesh/health", timeout=2)
        return r.json() if r.status_code==200 else None
    except:
        return None
print("WATCHDOG v4.2 ALL HEALTH", flush=True)
while True:
    ts = datetime.datetime.now().isoformat()
    all_ok=True
    status={}
    for port, svc in NODES.items():
        h=check(port)
        if not h:
            print(f"[{ts}] DOWN {svc}:{port} -> restart", flush=True)
            subprocess.call(["sv","restart",svc])
            all_ok=False
            status[str(port)]="DOWN-RESTART"
            try:
                with open(PROD_FILE,"a") as f:
                    f.write(f"V4.2 WATCHDOG RESTART {svc} {port} {ts}\n")
            except: pass
        else:
            status[str(port)]=f"UP {h.get('uptime_sec')}s pid {h.get('pid')} mesh {h.get('mesh')}"
    try:
        with open(LOG,"a") as lf:
            lf.write(json.dumps({"ts":ts,"status":status,"all_ok":all_ok})+"\n")
    except: pass
    if MESH_FILE.exists():
        try:
            m=json.loads(MESH_FILE.read_text())
            m["last_watchdog_check"]=ts
            m["watchdog_status"]=status
            m["version"]="v4.2-autoheal-4-nodes-runsv-all-health"
            m["verified"]="V4.2_AUTOHEAL_ALL_HEALTH"
            m["watchdog"]="mesh-watchdog-9999 every 15s v4.2 all /mesh/health"
            MESH_FILE.write_text(json.dumps(m, indent=2, ensure_ascii=False))
            pathlib.Path("MESH-v1.7.json").write_text(json.dumps(m, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"mesh err {e}", flush=True)
    time.sleep(15)
