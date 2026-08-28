import time
import random

# 1. Модуль Spintax (Рандомизация текста для обхода спам-фильтров)
def generate_message(name):
    greetings = ["Здравствуйте", "Добрый день", "Приветствую"]
    intros = ["у нас есть решение", "хочу предложить инструмент", "мы запустили систему"]
    
    greeting = random.choice(greetings)
    intro = random.choice(intros)
    
    return f"{greeting}, {name}! {intro} для контроля задач и снижения издержек."

# 2. База целей (Топливо)
targets = [
    {"name": "ТОО Вектор (Склад)", "phone": "+77771112233"},
    {"name": "ИП Логистик", "phone": "+77772223344"},
    {"name": "Автопарк №3", "phone": "+77773334455"}
]

print("==================================================")
print("    A18 AUTO-SENDER CORE | STATUS: ARMED")
print("==================================================")

# 3. Движок и Антибан-система
for target in targets:
    message = generate_message(target['name'])
    print(f"[->] ОТПРАВКА НА: {target['phone']}")
    print(f"[TEXT] {message}")
    
    # Плавающий тайминг от 3 до 8 секунд, чтобы имитировать живого человека
    sleep_time = random.uniform(3.0, 8.0)
    print(f"[*] Антибан-пауза: {sleep_time:.1f} сек...\n")
    time.sleep(sleep_time)

print("[✓] Рассылка завершена. Все цели отработаны.")
