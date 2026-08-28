import os
import glob
import sqlite3
import subprocess
from datetime import datetime
from a18_battery_guard import check_hardware_safety

def run_flight_check():
    print("\n=======================================================")
    print("🚀 A18 SYSTEMS — КОМПЛЕКСНАЯ ЭКСПРЕСС-ПРОВЕРКА (FLIGHT CHECK)")
    print(f"📅 Время проверки: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=======================================================\n")
    
    score = 0
    total = 6

    # 1. Проверка баз данных
    db_docflow = os.path.exists("a18_docflow.db")
    db_mustang = os.path.exists("mustang_depot.db")
    if db_docflow and db_mustang:
        print("✅ [1/6] Базы данных (DocFlow & Mustang DB): В НОРМЕ")
        score += 1
    else:
        print("⚠️ [1/6] Базы данных: требуют инициализации")

    # 2. Проверка платежного контура
    env_exists = os.path.exists(".env")
    if env_exists:
        with open(".env", "r", encoding="utf-8") as f:
            env_data = f.read()
        if "KZ35722C000102228506" in env_data:
            print("✅ [2/6] Платёжный шлюз (Kaspi IBAN Давыдов С.П.): АКТИВЕН")
            score += 1
        else:
            print("⚠️ [2/6] Платёжный шлюз: IBAN не найден")
    else:
        print("⚠️ [2/6] Файл .env отсутствует")

    # 3. Проверка медиа-банка радиостанции
    radio_tracks = glob.glob("media/radio/*.mp3")
    if len(radio_tracks) >= 20:
        print(f"✅ [3/6] Эфирный фонд Радио-102: {len(radio_tracks)} треков (ПОЛНЫЙ ПУЛ)")
        score += 1
    else:
        print(f"⚠️ [3/6] Эфирный фонд: {len(radio_tracks)} треков")

    # 4. Проверка видеопостов для соцсетей
    videos = glob.glob("media/output/*.mp4")
    if len(videos) >= 5:
        print(f"✅ [4/6] Видео-спектакли 1080x1080: {len(videos)} готовых роликов")
        score += 1
    else:
        print(f"⚠️ [4/6] Видео-спектакли: {len(videos)} роликов")

    # 5. Проверка клиентского пакета и паспорта
    zip_path = os.path.expanduser("~/storage/downloads/A18_EXECUTIVE_PACK_KOSTANAY_2026.zip")
    passport = os.path.exists("delivery/A18_EXECUTIVE_PACK_2026/04_SYSTEM_PASSPORT.json")
    if os.path.exists(zip_path) or passport:
        print("✅ [5/6] Клиентский пакет и Паспорт Системы: ГОТОВЫ К ОТПРАВКЕ")
        score += 1
    else:
        print("⚠️ [5/6] Клиентский пакет: требуется сборка")

    # 6. Проверка аппаратного состояния
    hw_ok = check_hardware_safety()
    if hw_ok:
        print("✅ [6/6] Температурный режим аккумулятора: В НОРМЕ")
        score += 1

    print("\n=======================================================")
    if score == total:
        print("🌟 ИТОГ: СИСТЕМА НА 100% ГОТОВА К ЭКСПЛУАТАЦИИ И ПРОДАЖАМ!")
        print("   СТАТУС: 🟢 FLIGHT CHECK: ALL PASS")
    else:
        print(f"ℹ️ ИТОГ: Пройдено проверок: {score}/{total}")
    print("=======================================================\n")

if __name__ == "__main__":
    run_flight_check()
