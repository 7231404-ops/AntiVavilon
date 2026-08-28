#!/usr/bin/env python3
import subprocess
import time
import sys
import os

def print_banner():
    print("""
    ===================================================
      A18.SYSTEMS — ЕДИНЫЙ ПРОМЫШЛЕННЫЙ КОНТУР
      Объект: ТЧЭ-20 Костанай / ТС Костанай / Железорудная
      Статус: Zero-Cloud / Автономный режим ACTIVE
    ===================================================
    """)

def run_all_systems():
    print_banner()
    
    # 1. Запуск инициализации документооборота
    print("1️⃣ [DOCFLOW] Проверка и синхронизация цифровых журналов (КИП, ТО-2)...")
    subprocess.run([sys.executable, "init_docflow.py"])
    
    # 2. Генерация суточного акта
    print("\n2️⃣ [SAFETY ACT] Генерация запечатанного PDF Акта...")
    subprocess.run([sys.executable, "daily_act_generator.py"])
    
    # 3. Отправка акта в Telegram
    print("\n3️⃣ [TELEGRAM] Доставка юридического документа руководству...")
    subprocess.run([sys.executable, "send_act_to_tg.py"])
    
    # 4. Запуск 3D-Двойника в фоновом режиме
    print("\n4️⃣ [RUS-T 3D] Подъём Web3D-сервера цифрового двойника на порту 8088...")
    print("🌐 3D-Пульт доступен по адресу: http://localhost:8088")
    print("⚡️ Комплекс работает в автономном режиме. Для остановки нажмите Ctrl+C\n")
    
    try:
        # Запускаем web3d_server.py
        subprocess.run([sys.executable, "web3d_server.py"])
    except KeyboardInterrupt:
        print("\n🛑 Единый контур A18 остановлен пользователем.")

if __name__ == "__main__":
    run_all_systems()
