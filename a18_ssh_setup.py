# -*- coding: utf-8 -*-
import subprocess
import os

def setup_ssh_bridge():
    print("==================================================")
    print("      АКАДЕМИЯ А18 | МОДУЛЬ I: СЕТЕВОЙ МОСТ       ")
    print("==================================================")
    
    # Запускаем SSH-сервер внутри Termux
    try:
        subprocess.run(['sshd'], check=True)
        print("[🟢] SSH-сервер успешно инициализирован на порту 8022.")
    except Exception as e:
        print(f"[⚠️] Сервер sshd уже запущен или занят: {e}")
        
    # Узнаем имя текущего системного пользователя Termux
    whoami = subprocess.run(['whoami'], capture_output=True, text=True).stdout.strip()
    
    # Узнаем локальный IP-адрес устройства в сети Wi-Fi
    ip_cmd = "ip route get 1.1.1.1 | grep -oP 'src \\K\\S+'"
    ip_res = subprocess.run(ip_cmd, shell=True, capture_output=True, text=True)
    local_ip = ip_res.stdout.strip() if ip_res.returncode == 0 else "ВАШ_IP_АДРЕС"
    
    print("\n📝 ИНСТРУКЦИЯ ДЛЯ УДАЛЕННОГО КОНТРОЛЯ:")
    print("--------------------------------------------------")
    print("Чтобы подключиться к этому суверенному контуру")
    print("с компьютера или другого телефона в той же сети,")
    print("введите в терминале вашего ПК следующую команду:")
    print(f"👉 ssh {whoami}@{local_ip} -p 8022")
    print("--------------------------------------------------")
    print("[✅] Урок №3 успешно интегрирован в среду.")

if __name__ == "__main__":
    setup_ssh_bridge()
