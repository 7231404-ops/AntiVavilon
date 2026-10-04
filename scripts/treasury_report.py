import sys
import os
import sqlite3
import csv
from datetime import datetime

GREEN = "\033[92m"
GOLD = "\033[93m"
CYAN = "\033[96m"
GRAY = "\033[90m"
RESET = "\033[0m"

DB_PATH = os.path.expanduser("~/AntiVavilon/antivavilon.db")
LOGS_DIR = os.path.expanduser("~/AntiVavilon/logs")

def generate_report(since: str = None, until: str = None):
    os.makedirs(LOGS_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    query = """
        SELECT o.order_id, o.service_code, s.title, o.client_name, o.amount_kzt, o.created_at, o.status
        FROM orders o
        JOIN treasury_services s ON o.service_code = s.service_code
        WHERE o.status = 'ISSUED_CONFIRMED'
    """
    params = []
    if since:
        query += " AND o.created_at >= ?"
        params.append(f"{since} 00:00:00")
    if until:
        query += " AND o.created_at <= ?"
        params.append(f"{until} 23:59:59")

    query += " ORDER BY o.created_at ASC"

    cur.execute(query, params)
    rows = cur.fetchall()

    # Сводка по категориям
    cur.execute("""
        SELECT s.title, COUNT(o.order_id), SUM(o.amount_kzt)
        FROM orders o
        JOIN treasury_services s ON o.service_code = s.service_code
        WHERE o.status = 'ISSUED_CONFIRMED'
        GROUP BY s.service_code
    """)
    category_summary = cur.fetchall()
    conn.close()

    total_orders = len(rows)
    total_kzt = sum(r[4] for r in rows) if rows else 0
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    period_str = f"{since or 'НАЧАЛО'} — {until or 'ТЕКУЩИЙ МОМЕНТ'}"

    print(f"\n{CYAN}========================================================================================{RESET}")
    print(f"{GOLD}             СУВЕРЕННОЕ КАЗНАЧЕЙСТВО TCH-20 // ПОЛНЫЙ ФИНАНСОВЫЙ СРЕЗ (P&L){RESET}")
    print(f"{GRAY}       Узел: КОСТАНАЙ | Ст. 395 ГК РК | Время фиксации: {now_str}{RESET}")
    print(f"{CYAN}========================================================================================{RESET}")
    print(f"Период выборки : {period_str}\n")

    print(f"{'#':<3} | {'ОРДЕР':<22} | {'КОД':<13} | {'КЛИЕНТ':<10} | {'СУММА (KZT)':<11} | {'ДАТА ФИКСАЦИИ'}")
    print("-" * 88)

    for idx, r in enumerate(rows, start=1):
        oid, code, title, client, amount, created, status = r
        print(f"{idx:<3} | {oid:<22} | {code:<13} | {client:<10} | {amount:<11} | {created}")

    print("-" * 88)
    print(f"\n{GOLD}--- РАСКЛАДКА ПО НАПРАВЛЕНИЯМ МОНЕТИЗАЦИИ ---{RESET}")
    for cat_title, count, cat_sum in category_summary:
        print(f"• {cat_title:<45} : {count:>2} шт. | {cat_sum:>10,} KZT".replace(",", " "))

    print("-" * 88)
    print(f"{GOLD}ИТОГО ОРДЕРОВ:{RESET} {total_orders} шт.")
    print(f"{GREEN}ВАЛОВАЯ КАЗНА УЗЛА:{RESET} {total_kzt:,} KZT\n".replace(",", " "))

    # Сохранение реестров
    month_key = datetime.now().strftime("%Y%m")
    txt_path = os.path.join(LOGS_DIR, f"treasury_{month_key}.txt")
    csv_path = os.path.join(LOGS_DIR, f"treasury_{month_key}.csv")

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"TCH-20 COMPLETE TREASURY REPORT // {now_str}\n")
        f.write(f"Период: {period_str}\nИтого казна: {total_kzt} KZT\n\n")
        for r in rows:
            f.write(f"{r[0]} | {r[1]} | {r[3]} | {r[4]} KZT | {r[5]}\n")

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "service_code", "title", "client_name", "amount_kzt", "created_at", "status"])
        for r in rows:
            writer.writerow(r)

    print(f"[+] Текстовый аудит сохранен : {txt_path}")
    print(f"[+] Реестровый CSV сохранен   : {csv_path}\n")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="TCH-20 Full Treasury Reporter")
    parser.add_argument("--since", help="Начальная дата (YYYY-MM-DD)")
    parser.add_argument("--until", help="Конечная дата (YYYY-MM-DD)")
    args = parser.parse_args()

    generate_report(args.since, args.until)
