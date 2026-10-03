#!/usr/bin/env python3
"""TCH-20 UNION P&L: orders + commercial_artifacts"""
import os, sqlite3
from datetime import datetime

DB = os.path.expanduser("~/AntiVavilon/antivavilon.db")
GREEN, GOLD, CYAN, GRAY, RESET = "\033[92m", "\033[93m", "\033[96m", "\033[90m", "\033[0m"

def report():
    conn = sqlite3.connect(DB); cur = conn.cursor()
    
    cur.execute("SELECT COUNT(*), COALESCE(SUM(amount_kzt),0) FROM orders WHERE status='ISSUED_CONFIRMED'")
    o_cnt, o_sum = cur.fetchone()
    
    cur.execute("SELECT COUNT(*), COALESCE(SUM(price),0) FROM commercial_artifacts WHERE status='PAID'")
    p_cnt, p_sum = cur.fetchone()
    
    cur.execute("SELECT COUNT(*), COALESCE(SUM(price),0) FROM commercial_artifacts WHERE status='ISSUED_UNPAID'")
    u_cnt, u_sum = cur.fetchone()
    
    cur.execute("SELECT COUNT(*), COALESCE(SUM(price),0) FROM commercial_artifacts WHERE status='REVOKED'")
    r_cnt, r_sum = cur.fetchone()
    conn.close()
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n{CYAN}{'='*74}{RESET}")
    print(f"{GOLD}          СУВЕРЕННОЕ КАЗНАЧЕЙСТВО TCH-20 // UNION P&L{RESET}")
    print(f"{GRAY}   Узел: КОСТАНАЙ | Время: {now}{RESET}")
    print(f"{CYAN}{'='*74}{RESET}")
    print(f"  {'ИСТОЧНИК':<38} {'ШТ':>4}  {'СУММА (KZT)':>15}")
    print(f"  {'-'*68}")
    print(f"  {GOLD}COMMERCIAL_ARTIFACTS (PAID){RESET:<30} {p_cnt:>4}  {p_sum:>15,}".replace(",", " "))
    print(f"  ORDERS (ISSUED_CONFIRMED){'':<20} {o_cnt:>4}  {o_sum:>15,}".replace(",", " "))
    print(f"  {'-'*68}")
    print(f"  {GREEN}ИТОГО РЕАЛЬНАЯ КАССА{RESET}{'':<22} {p_cnt+o_cnt:>4}  {p_sum+o_sum:>15,}".replace(",", " "))
    print(f"\n  {GOLD}ОЖИДАЮТ ОПЛАТЫ (UNPAID){RESET}{'':<20} {u_cnt:>4}  {u_sum:>15,}".replace(",", " "))
    print(f"  ОТОЗВАНО (REVOKED){'':<24} {r_cnt:>4}  {r_sum:>15,}".replace(",", " "))

if __name__ == "__main__":
    report()
