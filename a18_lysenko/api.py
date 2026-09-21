from .mesh import get_mesh, broadcast_event
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime
import hashlib, os, sqlite3, time
from.gate import EvidenceGate
from.telegram_alert import send_alert

app = FastAPI(title="A18 Lysenko MVP - AntiVavilon GOLD", version="5.6-telegram-alert")
gate = EvidenceGate()

class EvidenceIn(BaseModel):
    id: str
    type: str
    created_at: str = None
    source: Dict[str, Any] = {"trust_level": 90}
    payload: str
    payload_hash: str = None
    chain_of_custody: List = []
    cross_refs: List = []
    plausibility_flags: List = []
    verification_level: int = 3
    corroborated_by: List = []
    legally_admissible: bool = True
    def __init__(self, **data):
        super().__init__(**data)
        if self.created_at is None:
            object.__setattr__(self, 'created_at', datetime.utcnow().isoformat())
        if self.payload_hash is None:
            object.__setattr__(self, 'payload_hash', hashlib.sha256(self.payload.encode()).hexdigest())

def save_to_db(ev: dict):
    try:
        db_path = os.path.expanduser("~/AntiVavilon/data/a18lysenkomvp.db")
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE IF NOT EXISTS evidence (id TEXT PRIMARY KEY, payload_hash TEXT UNIQUE, created_at TEXT)")
        conn.execute("INSERT OR IGNORE INTO evidence (id, payload_hash, created_at) VALUES (?,?,?)",
                     (ev["id"], ev["payload_hash"], ev["created_at"]))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"DB save error: {e}")

_START = time.time()

@app.get("/")
def root():
    return {"status": "A18 Lysenko Gate is UP", "gate": "G1-G12 FAIL-CLOSED", "version": "v5.6-telegram-alert", "db": gate.db_path}

@app.get("/mesh/nodes")
def mesh_nodes():
    return get_mesh()

@app.get("/mesh/health")
def mesh_health():
    m = get_mesh()
    return {
        "node": "lysenko_gate",
        "port": 8002,
        "mesh": "v4.2-health",
        "status": "UP",
        "version": m.get("version"),
        "uptime_sec": int(time.time()-_START),
        "pid": os.getpid(),
        "ts": time.time(),
        "runsv": True,
        "gate": "v5.6-telegram-alert"
    }

@app.post("/mesh/broadcast")
def mesh_broadcast(event: dict):
    return broadcast_event(event.get("type","UNKNOWN"), event)

@app.get("/health")
def health():
    return {"ok": True, "module": "a18_lysenko", "db_path": gate.db_path}

@app.post("/evidence/verify")
def verify_evidence(data: EvidenceIn):
    try:
        ev = data.model_dump()
    except:
        ev = data.dict()
    result = gate.run(ev)
    d = result.to_dict()
    if result.verdict == "ACCEPTED":
        save_to_db(ev)
    else:
        send_alert(d)
    return d

@app.post("/evidence/verify/quick")
def verify_quick(payload: str):
    ev = {
        "id": f"quick_{hashlib.sha256(payload.encode()).hexdigest()[:8]}",
        "type": "doc",
        "created_at": datetime.utcnow().isoformat(),
        "source": {"trust_level": 90},
        "payload": payload,
        "payload_hash": hashlib.sha256(payload.encode()).hexdigest(),
        "chain_of_custody": [{"who": "sergey"}],
        "verification_level": 3,
        "corroborated_by": ["src1", "src2"],
        "cross_refs": ["ref1"],
        "legally_admissible": True
    }
    result = gate.run(ev)
    d = result.to_dict()
    if result.verdict == "ACCEPTED":
        save_to_db(ev)
    else:
        send_alert(d)
    return d
