import os
import time
import subprocess
from db import get_db

def render_dashboard():
    os.system("clear")
    print("╔═══════════════════════════════════════════════════════════════════════╗")
    print("║            ANTI-VAVILON SOVEREIGN MESH // LIVE RADAR                  ║")
    print("╚═══════════════════════════════════════════════════════════════════════╝")
    
    # 1. Процессы
    gw = subprocess.getoutput("pgrep -f 'ai_gateway.py'")
    cf = subprocess.getoutput("pgrep -f 'cloudflared'")
    cr = subprocess.getoutput("pgrep -f 'crond'")
    
    gw_st = f"\033[32mACTIVE (PID {gw.split()[0]})\033[0m" if gw else "\033[31mDEAD\033[0m"
    cf_st = f"\033[32mONLINE (PID {cf.split()[0]})\033[0m" if cf else "\033[31mOFFLINE\033[0m"
    cr_st = "\033[32mRUNNING\033[0m" if cr else "\033[31mSTOPPED\033[0m"

    print(f" [*] Gateway (9005): {gw_st} | CF Tunnel: {cf_st} | Cron: {cr_st}")
    print(f" [*] Public URL:     \033[36mhttps://api.a18.systems/v1\033[0m")
    print("─"*71)
    
    # 2. Метрики БД
    with get_db() as conn:
        clients = conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
        txs = conn.execute("SELECT COUNT(*), SUM(charged_usd) FROM transactions").fetchone()
        tx_count = txs[0] or 0
        total_rev = txs[1] or 0.0

    print(f" [📊] Всего клиентов: \033[33m{clients}\033[0m | Обработано транзакций: \033[33m{tx_count}\033[0m | Выручка: \033[32m${total_rev:.6f}\033[0m")
    print("─"*71)
    
    # 3. Последние 5 запросов
    print(" [📜] ПОСЛЕДНИЕ СОБЫТИЯ ШЛЮЗА (gateway.log):")
    log_lines = subprocess.getoutput("tail -n 5 ~/AntiVavilon/gateway.log").split("\n")
    for l in log_lines:
        print(f"   {l[:68]}")
    print("─"*71)
    print(" Нажмите Ctrl+C для выхода в командную строку.")

if __name__ == "__main__":
    try:
        while True:
            render_dashboard()
            time.sleep(3)
    except KeyboardInterrupt:
        print("\n[+] Выход из радара.")
