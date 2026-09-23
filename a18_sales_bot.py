import telebot, sqlite3, os, secrets, string
from datetime import datetime
TOKEN_FILE=os.path.expanduser("~/AntiVavilon/.bot_token")
DB_PATH=os.path.expanduser("~/AntiVavilon/antivavilon.db")
API_URL="https://api.a18.systems/v1"
def load_bot_token():
    with open(TOKEN_FILE,"r") as f:
        raw=f.read().strip()
        return raw.split("=",1)[1].strip().strip('"').strip("'") if "=" in raw else raw.strip()
BOT_TOKEN=load_bot_token()
bot=telebot.TeleBot(BOT_TOKEN, threaded=False)
def init_db():
    os.makedirs(os.path.dirname(DB_PATH),exist_ok=True)
    conn=sqlite3.connect(DB_PATH)
    cur=conn.cursor()
    try: cur.execute("SELECT tg_id FROM clients LIMIT 1")
    except: cur.execute("ALTER TABLE clients ADD COLUMN tg_id INTEGER")
    try: cur.execute("SELECT sovereign FROM clients LIMIT 1")
    except:
        try: cur.execute("ALTER TABLE clients ADD COLUMN sovereign INTEGER DEFAULT 1")
        except: pass
    conn.commit();conn.close()
def gen_token(tg_id=None):
    rand=''.join(secrets.choice(string.ascii_letters+string.digits) for _ in range(24))
    return f"sk-a18-tg{tg_id}-{rand}" if tg_id else f"sk-a18-{rand}"
def create_client(name,balance,tg_id):
    token=gen_token(tg_id)
    conn=sqlite3.connect(DB_PATH);cur=conn.cursor()
    cur.execute("INSERT OR REPLACE INTO clients (token,client_name,balance_usd,rate_per_1k,is_active,tg_id,sovereign) VALUES (?,?,?,?,?,?,?)",
                (token,name,float(balance),0.002,1,tg_id,1))
    conn.commit();conn.close()
    return token
def get_balance(token):
    conn=sqlite3.connect(DB_PATH);cur=conn.cursor()
    cur.execute("SELECT balance_usd,client_name,is_active FROM clients WHERE token=?",(token,))
    row=cur.fetchone();conn.close();return row
def get_my_keys(tg_id):
    conn=sqlite3.connect(DB_PATH);cur=conn.cursor()
    cur.execute("SELECT token,balance_usd,client_name,created_at FROM clients WHERE tg_id=? ORDER BY rowid DESC LIMIT 10",(tg_id,))
    rows=cur.fetchall();conn.close();return rows
def count_all():
    conn=sqlite3.connect(DB_PATH);cur=conn.cursor()
    cur.execute("SELECT COUNT(*),COALESCE(SUM(balance_usd),0) FROM clients")
    c,s=cur.fetchone();conn.close();return c,s
init_db()
@bot.message_handler(commands=['start'])
def start(m):
    cnt,total=count_all()
    text=f"⚡ AntiVavilon GOLD v5.6 TCH-20 Kostanay ACTIVE\n\nAPI: {API_URL}\nМодель: deepseek-v3-sovereign sovereign:true\nКлиентов: {cnt} | Пул: {total:.2f}$\nID: {m.from_user.id}\n\n/buy - купить ключ 10$\n/gen NAME\n/balance TOKEN\n/mykeys"
    markup=telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🛒 Купить ключ 10$","/mykeys","/status")
    bot.send_message(m.chat.id,text,reply_markup=markup)
@bot.message_handler(commands=['status'])
def status(m):
    cnt,total=count_all()
    bot.send_message(m.chat.id,f"📊 База: {cnt} клиентов, {total:.2f}$\nGateway 9005 ACTIVE")
@bot.message_handler(commands=['buy'])
def buy(m):
    try:
        tg_id=m.from_user.id
        name=f"tg_{tg_id}_{int(datetime.now().timestamp())}"
        token=create_client(name,10.0,tg_id)
        text=f"✅ Ключ создан! 10$\n\n`{token}`\n\ncurl {API_URL}/models -H \"Authorization: Bearer {token}\"\n\nБаланс: /balance {token}\nВсе: /mykeys"
        bot.send_message(m.chat.id,text,parse_mode="Markdown")
    except Exception as e:
        bot.send_message(m.chat.id,f"❌ Ошибка: {e}")
@bot.message_handler(func=lambda m: m.text and "Купить ключ" in m.text)
def buy_btn(m): return buy(m)
@bot.message_handler(commands=['gen'])
def gen(m):
    try:
        parts=m.text.split(maxsplit=1)
        if len(parts)<2:
            bot.send_message(m.chat.id,"Использование: /gen ИМЯ");return
        client_name=parts[1].strip().replace(" ","_")[:32]
        token=create_client(client_name,10.0,m.from_user.id)
        bot.send_message(m.chat.id,f"✅ `{client_name}` создан\nКлюч: `{token}`\n10$",parse_mode="Markdown")
    except Exception as e:
        bot.send_message(m.chat.id,f"❌ Ошибка: {e}")
@bot.message_handler(commands=['balance'])
def balance(m):
    parts=m.text.split(maxsplit=1)
    if len(parts)<2:
        bot.send_message(m.chat.id,"Использование: /balance sk-a18-...");return
    row=get_balance(parts[1].strip())
    if not row: bot.send_message(m.chat.id,"❌ Ключ не найден")
    else: bot.send_message(m.chat.id,f"💳 {row[1]}\nБаланс: {row[0]}$\nАктивен: {bool(row[2])}")
@bot.message_handler(commands=['mykeys'])
def mykeys(m):
    rows=get_my_keys(m.from_user.id)
    if not rows:
        bot.send_message(m.chat.id,"У тебя пока нет ключей. Нажми /buy");return
    txt=f"🔑 Твои ключи ({len(rows)}):\n\n"
    for token,bal,name,created in rows: txt+=f"• {name} - {bal}$\n`{token}`\n\n"
    bot.send_message(m.chat.id,txt,parse_mode="Markdown")
print("🚀 Bot started TCH-20 FIXED")
bot.infinity_polling(timeout=30,long_polling_timeout=30)
