import asyncio, logging, sqlite3, os
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
import requests

def load_token():
    p = os.path.expanduser("~/AntiVavilon/bot_token.txt")
    if os.path.exists(p):
        return open(p).read().strip()
    return os.getenv("BOT_TOKEN", "")

BOT_TOKEN = load_token()
GATEWAY_URL = "http://127.0.0.1:9005"
CLIENTS_DB = os.path.expanduser("~/AntiVavilon/clients.db")
ANTIVAVILON_DB = os.path.expanduser("~/AntiVavilon/antivavilon.db")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="/status"), KeyboardButton(text="/users")],
        [KeyboardButton(text="/newuser test_client 100"), KeyboardButton(text="/topup test_client 50")],
        [KeyboardButton(text="/help")]
    ],
    resize_keyboard=True
)

def init_dbs():
    os.makedirs(os.path.dirname(CLIENTS_DB), exist_ok=True)
    c = sqlite3.connect(CLIENTS_DB)
    c.execute("CREATE TABLE IF NOT EXISTS clients (client_id TEXT PRIMARY KEY, balance REAL DEFAULT 0, token TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    c.commit(); c.close()
    c2 = sqlite3.connect(ANTIVAVILON_DB)
    c2.execute("CREATE TABLE IF NOT EXISTS clients (token TEXT PRIMARY KEY, client_name TEXT UNIQUE, balance_usd REAL DEFAULT 0, model TEXT DEFAULT 'gpt-3.5-turbo', is_active INTEGER DEFAULT 1, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    c2.commit(); c2.close()

def sync_gateway(name, bal, token):
    try: requests.post(f"{GATEWAY_URL}/admin/users", json={"token":token,"client_name":name,"balance_usd":float(bal),"model":"gpt-3.5-turbo","is_active":1}, timeout=5)
    except: pass

def get_gateway_status():
    try:
        r = requests.get(f"{GATEWAY_URL}/health", timeout=3)
        if r.status_code == 200: return True, r.json().get("node","TCH-20 Kostanay")
        return False, "offline"
    except: return False, "offline"

def get_stats():
    try:
        conn = sqlite3.connect(ANTIVAVILON_DB)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*), COALESCE(SUM(balance_usd),0) FROM clients")
        cnt, tot = cur.fetchone(); conn.close(); return cnt, tot
    except: return 0,0

@dp.message(Command("start"))
async def cmd_start(m: types.Message): await m.answer("🏴‍☠️ Комплекс A18 — ТЧ-20 Костанай (432 Hz)\n\n/status - состояние\n/users - список\n/newuser id 100 - создать\n/topup id 50 - пополнить", reply_markup=kb)

@dp.message(Command("help"))
async def cmd_help(m: types.Message): await m.answer("📖 /newuser test_client 100\n/topup test_client 50\nКлюч: promo_{client_id}", reply_markup=kb)

@dp.message(Command("status"))
async def cmd_status(m: types.Message):
    online, node = get_gateway_status()
    cnt, tot = get_stats()
    icon = "🟢 Онлайн" if online else "🔴 Офлайн"
    txt = f"Состояние комплекса A18:\n● Gateway (:9005): {icon}\n● Узел: {node} (432 Hz)\n● Время: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n● Клиентов в базе: {cnt}\n● Балансовый пул: {tot:.2f} USD/токен"
    await m.answer(txt, reply_markup=kb)

@dp.message(Command("users"))
async def cmd_users(m: types.Message):
    conn = sqlite3.connect(ANTIVAVILON_DB); cur = conn.cursor()
    cur.execute("SELECT client_name, balance_usd, token FROM clients ORDER BY created_at DESC LIMIT 20")
    rows = cur.fetchall(); conn.close()
    if not rows: await m.answer("База пуста", reply_markup=kb); return
    txt = "👥 Клиенты:\n" + "\n".join([f"• {n} — {b:.2f} USD | {t}" for n,b,t in rows])
    await m.answer(txt, reply_markup=kb)

@dp.message(Command("newuser"))
async def cmd_newuser(m: types.Message):
    args = m.text.split()
    if len(args)<3: await m.answer("⚠️ /newuser client_id 100", reply_markup=kb); return
    cid, bal = args[1], float(args[2]); token=f"promo_{cid}"
    for db in [CLIENTS_DB, ANTIVAVILON_DB]:
        conn=sqlite3.connect(db)
        if "antivavilon" in db: conn.execute("INSERT OR REPLACE INTO clients (token, client_name, balance_usd, is_active) VALUES (?,?,?,1)",(token,cid,bal))
        else: conn.execute("INSERT OR REPLACE INTO clients (client_id, balance, token) VALUES (?,?,?)",(cid,bal,token))
        conn.commit(); conn.close()
    sync_gateway(cid,bal,token)
    await m.answer(f"✅ {cid} создан. {bal:.2f} USD\nКлюч: {token}", reply_markup=kb)

@dp.message(Command("topup"))
async def cmd_topup(m: types.Message):
    args=m.text.split()
    if len(args)<3: await m.answer("⚠️ /topup client_id 50", reply_markup=kb); return
    cid, amt = args[1], float(args[2]); token=f"promo_{cid}"
    conn=sqlite3.connect(ANTIVAVILON_DB); cur=conn.cursor()
    cur.execute("SELECT balance_usd FROM clients WHERE client_name=?",(cid,))
    row=cur.fetchone(); cur_bal=row[0] if row else 0; new=cur_bal+amt
    conn.execute("INSERT OR REPLACE INTO clients (token, client_name, balance_usd, is_active) VALUES (?,?,?,1)",(token,cid,new)); conn.commit(); conn.close()
    conn2=sqlite3.connect(CLIENTS_DB); conn2.execute("INSERT OR REPLACE INTO clients (client_id, balance, token) VALUES (?,?,?)",(cid,new,token)); conn2.commit(); conn2.close()
    sync_gateway(cid,new,token)
    await m.answer(f"💳 {cid} пополнен на {amt:.2f}. Новый: {new:.2f}", reply_markup=kb)

async def main():
    init_dbs()
    logging.info("🚀 Бот A18 запущен в цикле polling...")
    await dp.start_polling(bot)

if __name__=="__main__": asyncio.run(main())
