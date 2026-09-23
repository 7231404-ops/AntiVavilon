import sqlite3, secrets, sys

balance = float(sys.argv[1]) if len(sys.argv) > 1 else 50.0
client_id = sys.argv[2] if len(sys.argv) > 2 else f"client_{secrets.token_hex(3)}"
key = f"sk_live_{secrets.token_hex(8)}"

conn = sqlite3.connect('/data/data/com.termux/files/home/billing.db')
c = conn.cursor()
cols = [col[1] for col in c.execute('PRAGMA table_info(accounts)').fetchall()]

if 'currency' in cols:
    c.execute('INSERT OR REPLACE INTO accounts (api_key, balance, user_id, currency) VALUES (?, ?, ?, ?)', (key, balance, client_id, 'USD'))
else:
    c.execute('INSERT OR REPLACE INTO accounts (api_key, balance, user_id) VALUES (?, ?, ?)', (key, balance, client_id))

conn.commit()
conn.close()

print(f"==========================================")
print(f"🔑 НОВЫЙ B2B КЛЮЧ: {key}")
print(f"💰 БАЛАНС:         ${balance} USD")
print(f"👤 КЛИЕНТ:         {client_id}")
print(f"==========================================")
