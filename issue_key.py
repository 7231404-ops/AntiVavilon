import sys
import secrets
import sqlite3

DB_PATH = "/data/data/com.termux/files/home/billing.db"

def issue_client_key(client_name: str, deposit_usd: float = 10.0, currency: str = "USD"):
    token_hex = secrets.token_hex(16)
    api_key = f"a18_sk_{token_hex}"
    user_id = f"client_{client_name.strip().lower()}"
    balance_str = f"{deposit_usd:.6f}"
    
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO accounts (api_key, balance, currency, user_id) VALUES (?, ?, ?, ?)",
            (api_key, balance_str, currency, user_id)
        )
        conn.commit()
    
    print("=========================================")
    print("✅ КЛИЕНТСКИЙ API-КЛЮЧ УСПЕШНО СОЗДАН")
    print("=========================================")
    print(f"👤 Клиент:           {client_name}")
    print(f"🆔 User ID:          {user_id}")
    print(f"💰 Стартовый баланс: ${deposit_usd:.2f} {currency}")
    print(f"🔑 API-Ключ:         {api_key}")
    print("=========================================")
    return api_key

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "demo_partner"
    deposit = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
    issue_client_key(name, deposit)
