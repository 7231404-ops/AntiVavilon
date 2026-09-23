import sys
import secrets
from db import get_db, init_db

init_db()

def list_clients():
    with get_db() as conn:
        clients = conn.execute("SELECT * FROM clients ORDER BY created_at DESC").fetchall()
        tx_stats = conn.execute("SELECT token, COUNT(*) as tx_count, SUM(charged_usd) as total_spent FROM transactions GROUP BY token").fetchall()
        stats_map = {row["token"]: row for row in tx_stats}

        print("\n" + "="*80)
        print(f"{'КЛИЕНТ':<24} | {'БАЛАНС ($)':<12} | {'ТАРИФ/1k':<10} | {'ЗАПРОСЫ':<8} | {'ВЫРУЧКА ($)':<10} | {'СТАТУС':<7}")
        print("="*80)
        
        total_vault = 0.0
        total_revenue = 0.0
        
        for c in clients:
            t = c["token"]
            bal = c["balance_usd"]
            rate = c["rate_per_1k"]
            st = stats_map.get(t, {"tx_count": 0, "total_spent": 0.0})
            spent = st["total_spent"] or 0.0
            tx_c = st["tx_count"]
            status = "ACTIVE" if c["is_active"] else "LOCKED"
            
            total_vault += bal
            total_revenue += spent
            
            print(f"{c['client_name'][:24]:<24} | ${bal:<11.6f} | ${rate:<9.4f} | {tx_c:<8} | ${spent:<9.6f} | {status}")
            print(f" └─ Token: {t}")

        print("="*80)
        print(f"💰 Депозитный фонд: ${total_vault:.6f} | 📈 Общая выручка: ${total_revenue:.6f}\n")

def add_client(name, deposit=10.0, rate=0.0020):
    token = f"sk-antivavilon-{secrets.token_hex(6)}"
    with get_db() as conn:
        conn.execute(
            "INSERT INTO clients (token, client_name, balance_usd, rate_per_1k) VALUES (?, ?, ?, ?)",
            (token, name, float(deposit), float(rate))
        )
    print(f"\n[+] Клиент '{name}' добавлен в SQLite!")
    print(f"[+] API-токен: {token}")
    print(f"[+] Баланс: ${deposit:.2f} | Тариф: ${rate}/1k токенов\n")

def deposit(token, amount):
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT balance_usd, client_name FROM clients WHERE token = ?", (token,))
        row = cur.fetchone()
        if not row:
            print(f"[-] Ошибка: токен {token} не найден в БД.")
            return
        new_bal = round(row["balance_usd"] + float(amount), 6)
        cur.execute("UPDATE clients SET balance_usd = ? WHERE token = ?", (new_bal, token))
        print(f"\n[+] Баланс {row['client_name']} пополнен на ${amount}. Новый баланс: ${new_bal:.6f}\n")

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "list":
        list_clients()
    elif sys.argv[1] == "add" and len(sys.argv) >= 3:
        dep = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
        rate = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0020
        add_client(sys.argv[2], dep, rate)
    elif sys.argv[1] == "deposit" and len(sys.argv) >= 4:
        deposit(sys.argv[2], sys.argv[3])
    else:
        print("Использование:")
        print("  python3 client_ctl.py list")
        print("  python3 client_ctl.py add <Имя_клиента> [Депозит] [Тариф]")
        print("  python3 client_ctl.py deposit <Token> <Сумма>")
