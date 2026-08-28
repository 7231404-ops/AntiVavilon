#!/usr/bin/env python3
"""Проверяет целостность файлов authority и подписи артефактов."""
import sys, json, hashlib
from pathlib import Path

# Добавляем корень проекта для абсолютных импортов
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from modules.a18_market_validation.authority.canonical_signer import verify_from_sig
from modules.a18_market_validation.authority.release_paths import PATHS

BASE = Path(__file__).resolve().parent
CHECK_FILE = BASE / "guard_self_check.json"

def check_guard_files():
    if not CHECK_FILE.exists():
        print("❌ Файл самопроверки отсутствует")
        return False
    expected = json.loads(CHECK_FILE.read_text())
    all_ok = True
    for fname, expected_hash in expected.items():
        fpath = BASE / fname
        if not fpath.exists():
            print(f"❌ Файл отсутствует: {fname}")
            all_ok = False
            continue
        actual_hash = hashlib.sha256(fpath.read_bytes()).hexdigest()
        if actual_hash != expected_hash:
            print(f"❌ Хеш не совпадает: {fname}")
            all_ok = False
    return all_ok

def check_artifact_signatures():
    all_signed = True
    for name, path in PATHS.items():
        if name == "release":
            continue
        if path.exists():
            if verify_from_sig(path):
                print(f"✓ {name} signature valid")
            else:
                print(f"❌ {name} signature invalid or missing")
                all_signed = False
    return all_signed

if __name__ == "__main__":
    guard_ok = check_guard_files()
    sigs_ok = check_artifact_signatures()
    if guard_ok and sigs_ok:
        print("✓ Целостность guard’а подтверждена")
    else:
        print("❌ ОБНАРУЖЕНО НАРУШЕНИЕ ЦЕЛОСТНОСТИ GUARD’А!")
        sys.exit(2)
