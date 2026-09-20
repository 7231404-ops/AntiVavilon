import os,time,json,sqlite3,asyncio,hashlib
from pathlib import Path
from aiohttp import web,ClientSession,ClientTimeout
WORKDIR=Path.home()/ "AntiVavilon"
DB_PATH=WORKDIR/"antivavilon.db"
PRIMARY_URL=os.getenv("UPSTREAM_BASE_URL","https://api.deepseek.com/v1").rstrip("/")
PRIMARY_KEY=os.getenv("UPSTREAM_API_KEY","")
BACKUP_URL=os.getenv("BACKUP_UPSTREAM_BASE_URL","https://openrouter.ai/api/v1").rstrip("/")
BACKUP_KEY=os.getenv("BACKUP_UPSTREAM_API_KEY","")
RATE_LIMIT=10
PRIMARY_TIMEOUT_SEC=8
TOTAL_TIMEOUT_SEC=45
request_counts={}
RATES={"deepseek-v3-sovereign":0.002,"deepseek-chat":0.0014,"default":0.002}
# BRAIN v3: cache 24h
_CACHE={}
def _cache_key(payload): return hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()[:16]
def log_system_alert(a,d):
 try:
  with sqlite3.connect(DB_PATH,timeout=5) as conn:
   conn.execute("INSERT INTO audit_log (timestamp,user,action,details) VALUES (datetime('now','localtime'),'AI Gateway',?,?);",(a,d));conn.commit()
 except Exception as e: print(f"Audit Err:{e}")
def get_client(token):
 try:
  with sqlite3.connect(DB_PATH,timeout=5) as conn:
   cur=conn.cursor();return cur.execute("SELECT rowid AS id,balance_usd,is_active FROM clients WHERE token=?;",(token,)).fetchone()
 except: return None
def deduct_balance(token,cost,model,total_tokens,provider_tag):
 try:
  with sqlite3.connect(DB_PATH,timeout=5) as conn:
   cur=conn.cursor();res=cur.execute("SELECT balance_usd FROM clients WHERE token=?;",(token,)).fetchone()
   if not res: return
   old=res[0];new=max(old-cost,0.0)
   cur.execute("UPDATE clients SET balance_usd=? WHERE token=?;",(new,token))
   cur.execute("INSERT INTO transactions (token,tokens_used,charged_usd) VALUES (?,?,?);",(token,total_tokens,cost))
   cur.execute("INSERT INTO balance_history (token,timestamp,amount_change,new_balance,reason) VALUES (?,datetime('now','localtime'),?,?,?);",(token,-cost,new,f"AI Gateway: {model} via {provider_tag}"))
   conn.commit()
 except Exception as e: print(f"Deduct Err:{e}")
async def query_upstream_with_retry(url,key,payload,timeout_sec,max_retries=3):
 # BRAIN: cache + 401 rotation + exp backoff
 ckey=_cache_key(payload)
 if ckey in _CACHE:
  ts,data=_CACHE[ckey]
  if time.time()-ts<86400:
   print(f"[CACHE HIT] {ckey}")
   return 200,data
 tokens=os.getenv("DEEPSEEK_TOKENS",key).split(",")
 last_status,last_data=500,{}
 for attempt in range(max_retries):
  cur_key=tokens[attempt % len(tokens)].strip() if tokens and tokens[0] else key
  endpoint=f"{url}/chat/completions"
  headers={"Authorization":f"Bearer {cur_key}","Content-Type":"application/json"}
  timeout=ClientTimeout(total=timeout_sec)
  try:
   async with ClientSession(timeout=timeout) as session:
    async with session.post(endpoint,json=payload,headers=headers) as resp:
     data=await resp.json()
     if resp.status==401:
      print(f"[401 attempt {attempt+1}/{max_retries}] rotating token")
      await asyncio.sleep(2**attempt)
      last_status,last_data=resp.status,data
      continue
     if resp.status==200:
      _CACHE[ckey]=(time.time(),data)
      if len(_CACHE)>1000: _CACHE.pop(next(iter(_CACHE)))
      return resp.status,data
     last_status,last_data=resp.status,data
     await asyncio.sleep(2**attempt)
  except Exception as e:
   print(f"[ERR attempt {attempt+1}] {e}")
   last_data={"error":str(e)}
   await asyncio.sleep(2**attempt)
 return last_status,last_data
async def handle_models(request):
 auth=request.headers.get("Authorization","");token=auth.replace("Bearer ","").strip();client=get_client(token)
 if not client or client[2]==0: return web.json_response({"error":"Forbidden"},status=403)
 return web.json_response({"object":"list","data":[{"id":"deepseek-v3-sovereign","object":"model","owned_by":"antivavilon"},{"id":"deepseek-chat","object":"model","owned_by":"antivavilon"}]})
async def handle_chat(request):
 auth=request.headers.get("Authorization","");token=auth.replace("Bearer ","").strip();client=get_client(token)
 if not client or client[2]==0: return web.json_response({"error":"Forbidden"},status=403)
 balance=client[1]
 if balance<=0.0001: return web.json_response({"error":"Insufficient balance"},status=402)
 now=time.time();history=request_counts.get(token,[]);history=[t for t in history if now-t<60]
 if len(history)>=RATE_LIMIT: return web.json_response({"error":"Rate limit"},status=429)
 history.append(now);request_counts[token]=history
 try: body=await request.json()
 except: body={}
 requested_model=body.get("model","deepseek-v3-sovereign")
 if not PRIMARY_KEY or "PLACEHOLDER" in PRIMARY_KEY or "ВАШ_" in PRIMARY_KEY or "mock" in PRIMARY_KEY:
  provider_used="sovereign_core+BRAIN_CACHE"
  messages=body.get("messages",[]);user_msg=messages[-1].get("content","") if messages else "Ping"
  ckey=_cache_key(body)
  if ckey in _CACHE:
   ts,data=_CACHE[ckey]
   if time.time()-ts<86400:
    print(f"[SOVEREIGN CACHE HIT] {ckey}")
    return web.json_response(data)
  resp_json={"id":f"chatcmpl-a18-{int(time.time())}","object":"chat.completion","created":int(time.time()),"model":requested_model,"choices":[{"index":0,"message":{"role":"assistant","content":f"Контур А18 активен. Запрос: {user_msg}"},"finish_reason":"stop"}],"usage":{"prompt_tokens":10,"completion_tokens":16,"total_tokens":26}}
  _CACHE[ckey]=(time.time(),resp_json)
  status_code=200
 else:
  primary_payload=dict(body)
  if requested_model=="deepseek-v3-sovereign": primary_payload["model"]="deepseek-chat"
  provider_used="primary"
  try:
   status_code,resp_json=await query_upstream_with_retry(PRIMARY_URL,PRIMARY_KEY,primary_payload,PRIMARY_TIMEOUT_SEC,max_retries=3)
   if status_code!=200: raise Exception(f"Primary {status_code}")
  except Exception as e:
   provider_used="fallback";log_system_alert("alert_upstream",f"Primary fail {str(e)[:40]}")
   backup_payload=dict(body)
   if requested_model in ["deepseek-v3-sovereign","deepseek-chat"]: backup_payload["model"]="deepseek/deepseek-chat"
   try: status_code,resp_json=await query_upstream_with_retry(BACKUP_URL,BACKUP_KEY,backup_payload,TOTAL_TIMEOUT_SEC,max_retries=2)
   except Exception as be: return web.json_response({"error":"All upstreams down"},status=503)
 if status_code!=200: return web.json_response({"error":"Upstream error","provider":provider_used,"status":status_code,"details":resp_json},status=status_code)
 usage=resp_json.get("usage",{});total_tokens=usage.get("total_tokens",150);rate=RATES.get(requested_model,RATES["default"]);actual_cost=round((total_tokens/1000.0)*rate,5)
 deduct_balance(token,actual_cost,requested_model,total_tokens,provider_used)
 resp_json["billing"]={"cost_usd":actual_cost,"remaining_balance_usd":max(balance-actual_cost,0.0),"total_tokens_billed":total_tokens,"provider":provider_used}
 return web.json_response(resp_json)
async def handle_status(request): return web.json_response({"status":"online","service":"a18-ai-gateway GOLD v5.4 + BRAIN v3 PATCH cache+retry 401","primary_url":PRIMARY_URL,"cache_size":len(_CACHE)})

# --- SOVEREIGN STOREFRONT & TRON VERIFIER ---
import sys
sys.path.insert(0, str(Path.home() / "AntiVavilon"))
import modules.tron_gate as tron_gate

async def handle_root(request):
    idx = Path.home() / "AntiVavilon" / "static" / "index.html"
    if idx.exists():
        return web.Response(text=idx.read_text(encoding="utf-8"), content_type="text/html")
    return web.Response(text="[A18] static/index.html not found", status=404)

async def handle_verify_tron(request):
    txid = request.query.get("txid", "").strip()
    product = request.query.get("product", "Артефакт").strip()
    try:
        price = int(float(request.query.get("price", 15)))
    except Exception:
        price = 15

    if not txid:
        return web.json_response({"status": "ERR", "error": "Empty txid"}, status=400)

    ok, ret = tron_gate.verify_tron_tx(txid, price)
    if ok:
        row_id, seal = tron_gate.register_payment(product, price, txid, client_name="Покупатель")
        return web.json_response({
            "status": "PAID",
            "order_id": row_id,
            "seal": seal,
            "key": f"SOV-{seal[:16].upper()}",
            "product": product
        })
    return web.json_response({"status": ret})

def make_app():
    app = web.Application()
    app.router.add_get("/", handle_root)
    app.router.add_get("/api/verify_tron", handle_verify_tron)
    app.router.add_get("/status", handle_status)
    app.router.add_get("/v1/models", handle_models)
    app.router.add_post("/v1/chat/completions", handle_chat)
    return app

if __name__=="__main__": web.run_app(make_app(),host="127.0.0.1",port=9005)
