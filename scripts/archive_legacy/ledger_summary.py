#!/usr/bin/env python3
"""
A18 SOVEREIGN LEDGER & TREASURY SUMMARY (0+0=1)
Генерирует актуальный Markdown-отчет по казне и ордерам для панели управления
"""
import sqlite3
import hashlib
import time
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"
OUTPUT_MD = BASE_DIR / "LEDGER_SNAPSHOT.md"

def build_ledger_snapshot():
    if not DB_PATH.exists():
        print(f"[-] База данных {DB_PATH} не обнаружена.")
        return

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        # Статистика по казне
        treasury_data = cur.execute("""
            SELECT 
                COUNT(*) as total_orders,
                SUM(CASE WHEN status = 'PAID' THEN price ELSE 0 END) as total_revenue,
                SUM(CASE WHEN status = 'PAID' THEN 1 ELSE 0 END) as paid_orders,
                SUM(CASE WHEN status = 'ISSUED_UNPAID' THEN 1 ELSE 0 END) as pending_orders,
                SUM(CASE WHEN status = 'ISSUED_UNPAID' THEN price ELSE 0 END) as pending_revenue
            FROM commercial_artifacts
        """).fetchone()

        # Все транзакции
        orders = cur.execute("""
            SELECT id, client, price, status, seal, created_at
            FROM commercial_artifacts
            ORDER BY id ASC
        """).fetchall()

    total_orders = treasury_data["total_orders"] or 0
    total_revenue = treasury_data["total_revenue"] or 0
    paid_orders = treasury_data["paid_orders"] or 0
    pending_orders = treasury_data["pending_orders"] or 0
    pending_revenue = treasury_data["pending_revenue"] or 0

    now_str = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())

    # Формируем контрольную пломбу реестра (Integrity Hash)
    raw_hash_data = f"{paid_orders}:{total_revenue}:{orders[-1]['seal'] if orders else 'EMPTY'}"
    ledger_seal = hashlib.sha256(raw_hash_data.encode()).hexdigest()[:16].upper()

    md = f"""# 🏛 КАЗНА И СУВЕРЕННЫЙ РЕЕСТР A18 (KOSTANAY CORE)

> **Статус контура:** АВТОНОМНЫЙ РЕЖИМ (0+0=1)  
> **Метка времени:** `{now_str}`  
> **Контрольная пломба реестра:** `{ledger_seal}`  

---

## 📊 Финансовая сводка

| Метрика | Значение | Статус |
| :--- | :--- | :--- |
| **Казна (Оплачено)** | **{total_revenue:,} KZT** | `PAID` |
| **Оплаченных ордеров** | **{paid_orders}** | Запечатано |
| **Ожидают оплаты** | **{pending_orders}** ({pending_revenue:,} KZT) | `ISSUED_UNPAID` |
| **Всего сделок в базе** | **{total_orders}** | Учтено в WAL |

---

## 📜 Реестр коммерческих артефактов

| ID | Субъект / Заказчик | Сумма (KZT) | Статус | Крипто-пломба | Дата фиксации |
| :---: | :--- | :---: | :---: | :---: | :--- |
"""

    for o in orders:
        status_badge = "🟢 `PAID`" if o["status"] == "PAID" else "🟡 `PENDING`"
        md += f"| #{o['id']} | {o['client']} | {o['price']:,} | {status_badge} | `{o['seal']}` | {o['created_at']} |\n"

    md += f"""
---

### 🛡 Параметры суверенитета и безопасности
* **Модель базы данных:** SQLite 3 (WAL Mode + PRAGMA synchronous=NORMAL)
* **Мера счета:** Славянская арифметика / Буквица / Алгоритм 0+0=1
* **Резервное копирование:** Ночной оффсайт `03:30` (Google Drive `a18remote:AntiVavilon_Backups`)
* **Механизм генерации:** Векторный паспорт SVG (`data/certificates/`)
"""

    OUTPUT_MD.write_text(md, encoding="utf-8")
    print(f"[✔] Сводка казны сформирована: {OUTPUT_MD}")
    print(f"[*] Баланс: {total_revenue} KZT | Оплачено: {paid_orders} ордеров")

if __name__ == "__main__":
    build_ledger_snapshot()
