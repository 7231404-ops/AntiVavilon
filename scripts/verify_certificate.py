import sys
import os
import json
import sqlite3
import hashlib
from glob import glob

GREEN = "\033[92m"
RED = "\033[91m"
GOLD = "\033[93m"
RESET = "\033[0m"

def verify_single(json_path: str) -> bool:
    if not os.path.exists(json_path):
        print(f"{RED}[✗] Файл не найден: {json_path}{RESET}")
        return False

    with open(json_path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except Exception as e:
            print(f"{RED}[✗] Ошибка чтения JSON: {e}{RESET}")
            return False

    order_id = data.get("order_id")
    name = data.get("client_name")
    bdate = data.get("birth_date", "НЕДОКУМЕНТИРОВАНО")
    root = data.get("matrix_root")
    weight = data.get("total_weight")
    stored_seal = data.get("sha256_seal")

    # 1. Проверка пломбы SHA-256
    raw_payload = f"{order_id}|{name}|{bdate}|ROOT:{root}|WEIGHT:{weight}|432Hz|0+0=1|KZ-CC-395"
    calculated_seal = hashlib.sha256(raw_payload.encode('utf-8')).hexdigest().upper()

    seal_valid = (calculated_seal == stored_seal)

    # 2. Сверка с записью в SQLite
    db_path = os.path.expanduser("~/AntiVavilon/antivavilon.db")
    db_valid = False
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("SELECT sha_seal, status FROM certificates WHERE order_id = ?", (order_id,))
        row = cur.fetchone()
        conn.close()
        if row and row[0] == stored_seal:
            db_status = row[1]
            if db_status == "ISSUED_CONFIRMED":
                db_valid = True
            else:
                db_valid = False
                print(f"├─ Статус в реестре: {RED}{db_status}{RESET}")

    # Вывод аудита
    print(f"┌─ АУДИТ АРТЕФАКТА: {GOLD}{order_id}{RESET}")
    print(f"├─ Держатель: {name} | Дата: {bdate}")
    print(f"├─ Корень матрицы: {root} (Вес: {weight})")
    print(f"├─ Криптопломба SHA-256: {'[' + GREEN + 'ПОДЛИННА' + RESET + ']' if seal_valid else '[' + RED + 'СКОМПРОМЕТИРОВАНА' + RESET + ']'}")
    print(f"└─ Запись в SQLite antivavilon.db: {'[' + GREEN + 'СОВПАДАЕТ' + RESET + ']' if db_valid else '[' + RED + 'НЕТ В РЕЕСТРЕ' + RESET + ']'}")

    return seal_valid and db_valid

def audit_all():
    certs_dir = os.path.expanduser("~/AntiVavilon/data/certificates")
    json_files = glob(os.path.join(certs_dir, "*.json"))
    if not json_files:
        print("Реестр пуст. Сертификатов для проверки нет.")
        return

    print(f"{GOLD}=== ПОЛНЫЙ АУДИТ ЦИФРОВОГО КАЗНАЧЕЙСТВА ({len(json_files)} шт.) ==={RESET}\n")
    valid_count = 0
    for path in sorted(json_files):
        if verify_single(path):
            valid_count += 1
        print()

    print(f"ИТОГ: Подтверждено {valid_count} из {len(json_files)} артефактов.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        audit_all()
    elif len(sys.argv) > 1:
        verify_single(sys.argv[1])
    else:
        # Проверяем последний выпущенный
        certs_dir = os.path.expanduser("~/AntiVavilon/data/certificates")
        json_files = glob(os.path.join(certs_dir, "*.json"))
        if json_files:
            latest = max(json_files, key=os.path.getctime)
            verify_single(latest)
        else:
            print("Укажите путь к JSON или флаг --all")
