import sys
import os
import hashlib

def verify_file(filepath):
    if not os.path.exists(filepath):
        print(f"❌ Ошибка: Файл '{filepath}' не найден.")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    hash_line_idx = -1
    stored_hash = None
    for idx, line in enumerate(lines):
        if line.startswith("DIGITAL SIGNATURE (SHA-256):"):
            hash_line_idx = idx
            stored_hash = line.split(":")[-1].strip()
            break

    if hash_line_idx == -1 or not stored_hash:
        print("⚠️ Ошибка: Документ не содержит цифровой подписи A18!")
        return

    body = "".join(lines[:hash_line_idx]).strip()
    calculated_hash = hashlib.sha256(body.encode('utf-8')).hexdigest()

    print("\n==================================================")
    print("      A18 SOVEREIGN AUDIT: ПРОВЕРКА ЦЕЛОСТНОСТИ   ")
    print("==================================================")
    print(f"📄 Файл: {filepath}")
    print(f"🔑 Ожидаемый хэш:  {stored_hash}")
    print(f"🔍 Фактический хэш: {calculated_hash}")
    print("--------------------------------------------------")

    if calculated_hash == stored_hash:
        print("✅ СТАТУС: ПОДЛИННОСТЬ ПОДТВЕРЖДЕНА (100% MATCH)")
        print("🛡️ Документ целостен и не подвергался правкам.")
    else:
        print("🚨 СТАТУС: ФАЛЬСИФИКАЦИЯ ОБНАРУЖЕНА! (HASH MISMATCH)")
        print("⚠️ Внимание! Текст документа был изменён!")
    print("==================================================\n")

if __name__ == "__main__":
    file_path = sys.argv[1] if len(sys.argv) > 1 else "sales/KP_ТОО_Заказчик.txt"
    verify_file(file_path)
