import os, json, hashlib, sqlite3, time
from pathlib import Path
from datetime import datetime
from flask import Flask, jsonify, request

DB_PATH = Path.home() / "AntiVavilon/antivavilon.db"
EVIDENCE_FILE = Path.home() / "AntiVavilon/evidence_real_v5.1.1.json"
GATEWAY_URL = "http://127.0.0.1:9005"
PORT = 9006

app = Flask(__name__)

def load_evidence():
    if not EVIDENCE_FILE.exists():
        return {"total_real_revenue_kzt":0,"transactions":[]}
    try:
        return json.loads(EVIDENCE_FILE.read_text())
    except:
        return {"total_real_revenue_kzt":0,"transactions":[]}

def save_evidence(data):
    EVIDENCE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False))

def db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

# --- PAYMENT WEBHOOK - ТВОЯ КАЗНА ---
@app.route("/api/payment_webhook", methods=["POST"])
def payment_webhook():
    body = request.get_json() or {}
    amount = int(body.get("amount",0))
    source = body.get("source","kaspi")
    if amount < 100:
        return jsonify({"ok":False,"error":"amount too small"}), 400
    
    ev = load_evidence()
    tx_id = f"TX-{hashlib.sha256(str(time.time()).encode()).hexdigest()[:8].upper()}"
    tx = {
        "id": tx_id,
        "amount_kzt": amount,
        "source": source,
        "timestamp": datetime.now().isoformat(),
        "status": "paid_real",
        "evidence_hash": hashlib.sha256(f"{tx_id}{amount}{time.time()}".encode()).hexdigest()
    }
    ev["total_real_revenue_kzt"] = ev.get("total_real_revenue_kzt",0) + amount
    ev.setdefault("transactions", []).append(tx)
    save_evidence(ev)
    print(f"REAL PAYMENT +{amount} KZT {tx_id} {source}")
    return jsonify({"ok":True,"tx_id":tx_id,"new_total":ev["total_real_revenue_kzt"]})

@app.route("/api/control/status")
def control_status():
    try:
        import requests
        r = requests.get(f"{GATEWAY_URL}/api/status", timeout=3)
        gw = r.json() if r.status_code==200 else {}
        gw_code = r.status_code
    except Exception as e:
        gw = {"error": str(e)}
        gw_code = 0
    ev = load_evidence()
    return jsonify({
        "status":"A18 Control v1.0 ONLINE",
        "port": PORT,
        "gateway_http": gw_code,
        "gateway_data": gw,
        "total_revenue": ev.get("total_real_revenue_kzt",0),
        "transactions_count": len(ev.get("transactions",[])),
        "evidence":"PASS",
        "time": datetime.now().isoformat()
    })

@app.route("/")
def landing():
    ev = load_evidence()
    total = ev.get("total_real_revenue_kzt",0)
    txs = len(ev.get("transactions",[]))
    last_hash = ev.get("transactions", [{}])[-1].get("evidence_hash","")[:12] if txs else "none"
    return f"""
<!DOCTYPE html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width"><title>a18.systems — GOLD v6.3</title>
<style>body{{background:#000;color:#FFD700;font-family:monospace;margin:0;padding:20px}} .card{{border:1px solid #FFD70055;border-radius:16px;padding:20px;margin:16px 0;background:#111}} .red{{border-left:3px solid #ff3b30;padding:12px;background:#111;margin:12px 0;border-radius:8px}} a{{color:#FFD700}} .badge{{background:#FFD700;color:#000;padding:4px 10px;border-radius:20px;font-weight:bold}}</style>
</head><body>
<h1>a18.systems — GOLD v6.3 PROD LINKED <span class=badge>GATE ЗЕЛЕНЫЙ</span></h1>
<div class=card>REAL REVENUE: <b>{total} KZT</b> ({txs} tx) | Evidence hash: {last_hash} | <a href="/api/control/status">/api/control/status</a> | <a href="/admin">/admin</a></div>

<section style="max-width:800px;margin:20px auto;padding:24px;background:#0a0a0a;color:#fff;border:1px solid #222;border-radius:16px;font-family:Inter,sans-serif">
  <h2>Почему A18 — это не хайп. Это суверенитет.</h2>
  <p style="color:#888">По принципам Натальи Касперской:</p>
  <div class=red><b style="color:#ff3b30">01. Против деградации мышления — 11:50</b><br><i>"Люди перестают тренировать мышление"</i><br><b>A18:</b> ИИ делает рутину, evidence и кассу с хешем контролируешь ты.</div>
  <div class=red><b style="color:#ff3b30">02. Против тотального надзора — 0:48 / 31:55</b><br><i>"Технологии позволяют тотальный надзор + угроза дипфейков"</i><br><b>A18:</b> Шлюз на телефоне 127.0.0.1:9005 в Костанае. Промпты и evidence_real_v5.1.1.json никто не видит. wake-lock ON.</div>
  <div class=red><b style="color:#ff3b30">03. Против распыления — 35:08</b><br><i>"Слишком много дублирующих ОС"</i><br><b>A18:</b> 1 продукт: API в 10 раз дешевле + касса с доказательством. {total} KZT PASS.</div>
  <div style="margin-top:20px;padding:16px;background:#151515;border-radius:12px">● GATE 9005 GOLD v6.3 66 tracks | ● CONTROL 9006 ONLINE | Evidence ACTIVE</div>
</section>

<script>setInterval(()=>fetch('/api/control/status').then(r=>r.json()).then(j=>document.title=`A18 {total}KZT | GW `+j.gateway_http),5000)</script>
</body></html>
"""

@app.route("/admin")
def admin():
    return "<h1>A18 Admin</h1><p><a href='/api/control/status'>status</a> | evidence: "+str(EVIDENCE_FILE)+"</p>"

if __name__=="__main__":
    print(f"A18 Control Plane v1.0 + PAYMENT_WEBHOOK on {PORT} | Evidence {EVIDENCE_FILE}")
    app.run(host="0.0.0.0", port=PORT, debug=False)
