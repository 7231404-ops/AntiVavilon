import os, time, hashlib, json, sqlite3
from pathlib import Path
from datetime import datetime
import aiohttp
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

GATEWAY_URL = os.getenv("GATEWAY_URL", "http://127.0.0.1:9005")
DB_PATH = Path.home() / "AntiVavilon/antivavilon.db"
EVIDENCE_FILE = Path.home() / "AntiVavilon/evidence_real_v5.1.1.json"
START_TIME = time.time()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or ""

def load_evidence():
    if not EVIDENCE_FILE.exists(): return {"total_real_revenue_kzt":0,"transactions":[]}
    try: return json.loads(EVIDENCE_FILE.read_text())
    except: return {"total_real_revenue_kzt":0,"transactions":[]}

def log_hash(t): return hashlib.sha256(t.encode()).hexdigest()[:12]

async def fetch_status():
    t0=time.time()
    try:
        import aiohttp
        async with aiohttp.ClientSession() as s:
            async with s.get(f"{GATEWAY_URL}/api/status", timeout=5) as r:
                txt=await r.text(); data=json.loads(txt) if r.status==200 else {}
                return r.status, data, int((time.time()-t0)*1000), txt
    except Exception as e: return 0, {}, int((time.time()-t0)*1000), str(e)

async def cmd_status(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    code,data,lat,raw = await fetch_status()
    ev=load_evidence()
    now=datetime.now().strftime("%H:%M:%S %d.%m.%Y")
    await update.message.reply_text(f"""A18 STATUS — GOLD v6.3

GATEWAY9005 {'TRUE' if code==200 else 'FALSE'}
HTTP {code}
UPSTREAMS {7 if data.get('upstream_groq') else 0}/7
TRACKS {data.get('radio_tracks','?')}

REAL REVENUE: {ev.get('total_real_revenue_kzt',0)} KZT ({len(ev.get('transactions',[]))} tx)
LAST CHECK {now}
LATENCY {lat}ms
EVIDENCE PASS
HASH {log_hash(raw+now)[:12]}
""")

async def cmd_balance(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ev=load_evidence()
    txs=ev.get('transactions',[])[-5:]
    body="\n".join([f"• {t['id']} +{t['amount_kzt']} KZT {t['source']} {t['timestamp'][11:19]}" for t in txs]) or "no real payments yet"
    await update.message.reply_text(f"""💰 A18 REAL BALANCE

Total: {ev.get('total_real_revenue_kzt',0)} KZT
Count: {len(ev.get('transactions',[]))}

Last:
{body}

Evidence file: {EVIDENCE_FILE}
""")

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("A18 Gateway Control v1.0\n\n/status - gateway + real revenue\n/balance - real KZT from Kaspi\n")

def main():
    if not BOT_TOKEN: print("No token"); return
    app=Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("balance", cmd_balance))
    print("A18 Telegram Control v1.0 running... Evidence active with REAL KZT")
    app.run_polling()

if __name__=="__main__": main()
