#!/usr/bin/env python3
import json
import os
import time
import hashlib

LEDGER_FILE = os.path.expanduser("~/AntiVavilon/ledger.json")
AUDIT_LOG_FILE = os.path.expanduser("~/AntiVavilon/audit_reports.log")

# Канонический числовой строй Буквицы
BUKVICA_MAP = {
    'А': 1, 'В': 2, 'Г': 3, 'Д': 4, 'Е': 5, 'S': 6, 'З': 7, 'И': 8, 'Ф': 500,
    'О': 70, 'П': 80, 'Р': 100, 'С': 200, 'Т': 300, 'У': 400, 'Х': 600, 'Ц': 900
}

def load_ledger():
    if not os.path.exists(LEDGER_FILE):
        genesis = [{
            "event": "GENESIS_TRANSITION",
            "state": 1,
            "timestamp": int(time.time()),
            "artifact": "SLAVIC_INIT_0+0=1"
        }]
        save_ledger(genesis)
        return genesis
    try:
        with open(LEDGER_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []

def save_ledger(data):
    with open(LEDGER_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def append_audit_log(entry):
    with open(AUDIT_LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def calculate_weight(code_str):
    code_str = code_str.strip().upper()
    total = 0
    for char in code_str:
        total += BUKVICA_MAP.get(char, 1) # По умолчанию вес 1
    return total

def cli_menu():
    ledger = load_ledger()
    while True:
        print("\n=== АВТОНОМНЫЙ ПУЛЬТ УПРАВЛЕНИЯ ANTIVAVILON ===")
        print("1. Новая транзакция (Славянский вес + Комиссия)")
        print("2. Сформировать срез отчета (Утро / День / Вечер)")
        print("3. Показать текущий реестр (Ledger)")
        print("4. Выход")
        choice = input("Выберите действие [1-4]: ").strip()

        if choice == "1":
            client_id = input("ID узла/клиента: ").strip() or "1853566764"
            code = input("Буквенный код (например, АВГД, ЗИФ): ").strip().upper()
            weight = calculate_weight(code)
            
            # 0+0=1: Алгоритм генерации оборота от веса
            gross = round(float(weight * 2), 2)
            fee = round(gross * 0.05, 2)
            net = round(gross - fee, 2)
            
            tx_raw = f"{client_id}:{code}:{time.time()}:{weight}"
            tx_id = hashlib.sha256(tx_raw.encode()).hexdigest()[:16]
            
            tx = {
                "tx_id": tx_id,
                "client_id": client_id,
                "code": code,
                "weight": weight,
                "gross": gross,
                "fee_retained": fee,
                "net": net,
                "status": "CONFIRMED",
                "timestamp": int(time.time())
            }
            ledger.append(tx)
            save_ledger(ledger)
            print(f"[УСПЕХ] TX: {tx_id} | Буквица: {code} | Вес: {weight} | Доход: {fee}")

        elif choice == "2":
            shift = input("Укажите тип среза (Утро / День / Вечер): ").strip().capitalize()
            # Фильтрация транзакций
            confirmed_txs = [item for item in ledger if "gross" in item]
            turnover = sum(item["gross"] for item in confirmed_txs)
            fees = sum(item["fee_retained"] for item in confirmed_txs)
            
            report = {
                "timestamp": int(time.time()),
                "shift": shift,
                "status": "SECURE",
                "active_state": 1,
                "metrics": {
                    "transactions_count": len(confirmed_txs),
                    "gross_turnover": round(turnover, 2),
                    "accumulated_fee": round(fees, 2)
                }
            }
            append_audit_log(report)
            print("\n--- ОТЧЕТ СРЕЗА ---")
            print(json.dumps(report, ensure_ascii=False, indent=2))

        elif choice == "3":
            print("\n--- ТЕКУЩИЙ РЕЕСТР ---")
            print(json.dumps(ledger, ensure_ascii=False, indent=2))

        elif choice == "4":
            print("Выход из пульта управления.")
            break
        else:
            print("Неверная команда.")

if __name__ == "__main__":
    cli_menu()
