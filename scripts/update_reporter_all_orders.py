from pathlib import Path
import re

rep_file = Path("/data/data/com.termux/files/home/AntiVavilon/scripts/daily_reporter.py")
code = rep_file.read_text(encoding="utf-8")

# Полная замена функции collect_metrics с агрегацией двух таблиц
metric_func = '''def collect_metrics():
    db_file = BASE / "orders.db"
    paid_orders = 0
    new_orders = 0
    total_orders = 0
    total_revenue = 0.0
    recent_paid_sum = []

    if db_file.exists():
        try:
            with sqlite3.connect(db_file, timeout=5) as conn:
                cur = conn.cursor()
                
                # 1. Основные заказы
                try:
                    cur.execute("SELECT status, amount FROM orders")
                    rows = cur.fetchall()
                    total_orders += len(rows)
                    for status, amount in rows:
                        st = str(status).upper()
                        amt = float(amount or 0)
                        if st in ("PAID", "SETTLED", "COMPLETED"):
                            paid_orders += 1
                            total_revenue += amt
                            if amt > 0:
                                recent_paid_sum.append(f"{int(amt)} KZT")
                        elif st in ("NEW", "PENDING"):
                            new_orders += 1
                except Exception:
                    pass

                # 2. СТО заказы
                try:
                    cur.execute("SELECT status, amount FROM sto_orders")
                    sto_rows = cur.fetchall()
                    total_orders += len(sto_rows)
                    for status, amount in sto_rows:
                        st = str(status).upper()
                        amt = float(amount or 0)
                        if st in ("PAID", "SETTLED", "ACCEPTED", "COMPLETED"):
                            paid_orders += 1
                            total_revenue += amt
                            if amt > 0:
                                recent_paid_sum.append(f"{int(amt)} KZT")
                        elif st in ("NEW", "PENDING"):
                            new_orders += 1
                except Exception:
                    pass
        except Exception:
            pass

    # Прямая проверка сервисов через сокеты и процессы
    svc_status = {
        "a18-web-8080": "OK" if check_port("127.0.0.1", 8080) else "DOWN",
        "cloudflared": "OK" if check_process("cloudflared") else "DOWN",
        "mesh-watchdog-9999": "OK" if (check_port("127.0.0.1", 9999) or check_process("dashboard.py")) else "DOWN"
    }

    # Сбор памяти
    mem_info = "Недоступно"
    try:
        with open("/proc/meminfo", "r") as f:
            lines = f.readlines()
            mem_total = 0
            mem_avail = 0
            for line in lines:
                if line.startswith("MemTotal:"):
                    mem_total = int(line.split()[1]) // 1024
                elif line.startswith("MemAvailable:"):
                    mem_avail = int(line.split()[1]) // 1024
            mem_used = mem_total - mem_avail
            mem_info = f"Занято: {mem_used}M / Свободно: {mem_avail}M"
    except Exception:
        pass

    return {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total": total_orders,
        "paid": paid_orders,
        "new": new_orders,
        "revenue": f"{int(total_revenue):,} KZT".replace(",", " "),
        "paid_list": ", ".join(recent_paid_sum[-3:]) if recent_paid_sum else "0",
        "services": svc_status,
        "mem": mem_info
    }'''

code = re.sub(r'def collect_metrics\(\):[\s\S]*?return \{[\s\S]*?"mem": mem_info\s*\}', metric_func, code)

# Добавляем строку Выручка в шаблон сообщения
old_msg = 'f"  • Оплачено (PAID): <b>{m[\'paid\']}</b>\\n"'
new_msg = 'f"  • Касса (Выручка): <b>{m[\'revenue\']}</b>\\n"\\\n        f"  • Оплачено (PAID/SETTLED): <b>{m[\'paid\']}</b>\\n"'
if old_msg in code and "Касса (Выручка)" not in code:
    code = code.replace(old_msg, new_msg)

rep_file.write_text(code, encoding="utf-8")
print("[✓] daily_reporter.py обновлен с поддержкой orders + sto_orders и подсчетом выручки.")
