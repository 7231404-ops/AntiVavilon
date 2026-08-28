import os
import sys
import subprocess

def clear():
    os.system('clear')

def show_header():
    print("======================================================================")
    print("      🚀 A18 OS — LOCAL-FIRST BUSINESS OPERATING SYSTEM v3.1          ")
    print("======================================================================")

def get_status():
    try:
        output = subprocess.check_output(["ps", "aux"]).decode()
        watchdog = "🟢 ACTIVE" if "a18_watchdog.py" in output else "🔴 STOPPED"
        sales = "🟢 ACTIVE" if "a18_sales_watcher.py" in output else "🔴 STOPPED"
    except Exception:
        watchdog, sales = "❓ UNKNOWN", "❓ UNKNOWN"
    return watchdog, sales

def main_menu():
    while True:
        clear()
        show_header()
        watchdog_status, sales_status = get_status()
        
        print(f"📊 СТАТУС ДЕМОНОВ:")
        print(f"   • Self-Healing Watchdog: {watchdog_status}")
        print(f"   • Sales Siren Watcher:  {sales_status}")
        print("----------------------------------------------------------------------")
        print("🎛️ ДЕЙСТВИЯ:")
        print("   [1] 📋 Посмотреть список всех аудитов")
        print("   [2] ➕ Добавить новый аудит (Интерактивно)")
        print("   [3] 💼 Сгенерировать КП по ID аудита")
        print("   [4] ✉️ Отправить КП клиенту в Telegram")
        print("   [5] 📢 Опубликовать анонс запуска A18 OS")
        print("   [6] 🧠 Запустить самообучение (Evaluator)")
        print("   [7] 🧬 Склонировать дочернего агента (Deployer)")
        print("----------------------------------------------------------------------")
        print("⚙️ УПРАВЛЕНИЕ ФОНОМ (POWER ENGINE):")
        print("   [8] 🚀 ЗАПУСТИТЬ ВСЕ ДЕМОНЫ")
        print("   [9] 🛑 ОСТАНОВИТЬ ВСЕ ДЕМОНЫ")
        print("  [10] 🔄 ПЕРЕЗАПУСТИТЬ ВСЕ ДЕМОНЫ")
        print("   [0] 🚪 Выход")
        print("======================================================================")
        
        choice = input("Выберите пункт меню [0-10]: ").strip()
        
        if choice == "1":
            os.system("python3 modules/a18_market_validation/process_audit.py list")
            input("\nНажмите Enter для продолжения...")
        elif choice == "2":
            os.system("python3 modules/a18_market_validation/process_audit.py add")
            input("\nНажмите Enter для продолжения...")
        elif choice == "3":
            audit_id = input("Введите ID аудита (например, 5): ").strip()
            if audit_id:
                os.system(f"python3 core/agents/proposal_agent.py {audit_id}")
            input("\nНажмите Enter для продолжения...")
        elif choice == "4":
            file_path = input("Введите путь к КП или Enter для последнего (data/proposals/proposal_ТОО_РЕМСЕРВИС_5.txt): ").strip()
            if not file_path:
                file_path = "data/proposals/proposal_ТОО_РЕМСЕРВИС_5.txt"
            os.system(f"python3 core/agents/send_proposal.py {file_path}")
            input("\nНажмите Enter для продолжения...")
        elif choice == "5":
            os.system("python3 send_launch.py")
            input("\nНажмите Enter для продолжения...")
        elif choice == "6":
            os.system("python3 core/a18_evaluator.py")
            input("\nНажмите Enter для продолжения...")
        elif choice == "7":
            name = input("Имя нового агента (например, support_bot): ").strip()
            if name:
                os.system(f"python3 core/a18_deployer.py {name}")
            input("\nНажмите Enter для продолжения...")
        elif choice == "8":
            os.system("nohup python3 core/a18_watchdog.py > watchdog.log 2>&1 &")
            print("🚀 Все фоновые демоны запущены!")
            input("\nНажмите Enter для продолжения...")
        elif choice == "9":
            os.system("pkill -f a18_watchdog; pkill -f a18_sales_watcher")
            print("🛑 Все фоновые демоны остановлены.")
            input("\nНажмите Enter для продолжения...")
        elif choice == "10":
            os.system("pkill -f a18_watchdog; pkill -f a18_sales_watcher")
            os.system("nohup python3 core/a18_watchdog.py > watchdog.log 2>&1 &")
            print("🔄 Все фоновые демоны успешно перезапущены!")
            input("\nНажмите Enter для продолжения...")
        elif choice == "0":
            print("\n👋 Выход из A18 OS. Система продолжает работать в фоне!")
            sys.exit(0)

if __name__ == "__main__":
    main_menu()
