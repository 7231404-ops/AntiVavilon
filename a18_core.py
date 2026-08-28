import os
import sqlite3
import time

def clear_screen():
    os.system('clear')

def show_crm():
    clear_screen()
    print("=== MUSTANG DB: БОЕВЫЕ ЦЕЛИ НА ПОНЕДЕЛЬНИК ===")
    try:
        conn = sqlite3.connect('/data/data/com.termux/files/home/AntiVavilon/data/mustang_depot.db')
        cursor = conn.cursor()
        cursor.execute("SELECT company, contact_person, status FROM b2b_targets")
        targets = cursor.fetchall()
        for t in targets:
            print(f"[ЦЕЛЬ] {t[0]} | {t[1]} | СТАТУС: {t[2]}")
        conn.close()
    except Exception as e:
        print(f"[!] Ошибка доступа к базе: {e}")
    input("\nНажми Enter для возврата в меню...")

def run_sender():
    clear_screen()
    print("=== ЗАПУСК АВТО-РАССЫЛЬЩИКА ===")
    # Здесь мы просто вызываем наш скрипт sender.py
    os.system('python sender.py')
    input("\nНажми Enter для возврата в меню...")

def run_extractor():
    clear_screen()
    print("=== ЗАПУСК ЭКСТРАКТОРА (0 + 0 = 1) ===")
    os.system('python parser.py')
    input("\nНажми Enter для возврата в меню...")

def main_menu():
    while True:
        clear_screen()
        print("==================================================")
        print("    A18.SYSTEMS COMMAND CENTER | CORE 2026")
        print("==================================================")
        print("1. [B2B] Показать цели на понедельник (CRM)")
        print("2. [MASS] Запустить авто-рассыльщик")
        print("3. [DATA] Запустить экстрактор данных")
        print("0. Выйти и погасить контур")
        print("==================================================")
        
        choice = input("Выбор операции (0-3): ")
        
        if choice == '1':
            show_crm()
        elif choice == '2':
            run_sender()
        elif choice == '3':
            run_extractor()
        elif choice == '0':
            print("[*] Контур деактивирован. Удачи, Командир.")
            break
        else:
            print("[!] Неверная команда.")
            time.sleep(1)

if __name__ == "__main__":
    main_menu()
