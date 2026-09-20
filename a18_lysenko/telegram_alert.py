import os, re, requests

def get_chat_id():
    try:
        with open(os.path.expanduser("~/AntiVavilon/data/last_chat_id.txt")) as f:
            return f.read().strip()
    except:
        return None

def get_token():
    try:
        with open(os.path.expanduser("~/AntiVavilon/.env")) as f:
            text = f.read()
            m = re.search(r'\d+:[A-Za-z0-9_-]{30,}', text)
            if m:
                return m.group(0)
    except:
        pass
    return os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ.get("BOT_TOKEN")

def send_alert(verdict_data: dict):
    token = get_token()
    chat_id = get_chat_id()
    if not token or not chat_id:
        print(f"[TG] skip: token={bool(token)} chat_id={chat_id}")
        return
    try:
        failed = [c for c in verdict_data.get("checks",[]) if not c.get("passed")]
        gate_id = failed[0].get("gate_id","?") if failed else "?"
        reason = failed[0].get("reason","unknown") if failed else "unknown"
        ev_id = verdict_data.get("evidence_id","unknown")
        verdict = verdict_data.get("verdict","REJECTED")
        text = f"🚨 A18 {verdict}\nID: {ev_id}\nGATE: {gate_id}\nReason: {reason[:300]}\nScore: {verdict_data.get('total_score')}"
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        r = requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=5)
        print(f"[TG] {r.status_code} {text[:80]}")
    except Exception as e:
        print(f"[TG] error {e}")
