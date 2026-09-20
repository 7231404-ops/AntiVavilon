import json, time, os
from pathlib import Path
import threading

MESH_FILE = Path.home() / "AntiVavilon" / "MESH-v2.0.json"
MESH_FALLBACK = Path.home() / "AntiVavilon" / "MESH-v1.7.json"

def get_mesh():
    for fp in [MESH_FILE, MESH_FALLBACK]:
        if fp.exists():
            try:
                data = json.loads(fp.read_text())
                # enrich live status if needed
                return data
            except:
                continue
    return {"version": "v2.0-final-4-nodes-permanent", "nodes": {}, "status": "NO_MANIFEST"}

def broadcast_event(event_type: str, payload: dict):
    mesh = get_mesh()
    event = {
        "ts": time.time(),
        "type": event_type,
        "payload": payload,
        "gate": "v5.6-telegram-alert",
        "nodes": list(mesh.get("nodes", {}).keys()),
        "version": mesh.get("version", "v2.0-final-4-nodes-permanent")
    }
    evidence_path = Path.home() / "AntiVavilon" / "data" / "mesh_broadcast.log"
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    with open(evidence_path, "a") as f:
        f.write(json.dumps(event) + "\n")

    def _forward():
        try:
            import requests
            for name, addr in mesh.get("nodes", {}).items():
                if name == "lysenko_gate":
                    continue
                try:
                    url = f"http://{addr}/mesh/event"
                    requests.post(url, json=event, timeout=1.5)
                except:
                    pass
        except ImportError:
            pass

    threading.Thread(target=_forward, daemon=True).start()
    return event
