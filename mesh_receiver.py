from fastapi import FastAPI
import json, time
from pathlib import Path

app = FastAPI()
LOG = Path.home() / "AntiVavilon" / "data" / "mesh_events.jsonl"

@app.post("/mesh/event")
def mesh_event(event: dict):
    event["received_at"] = time.time()
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a") as f:
        f.write(json.dumps(event) + "\n")
    print(f"[MESH] {event.get('type')} from {event.get('gate')}")
    return {"ok": True, "received": event.get("type")}

@app.get("/mesh/events")
def mesh_events():
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text().splitlines()[-20:]]
