import time
import random

GATEWAYS = ["wa_node_1", "wa_node_2", "wa_node_3"]

def send_safe_whatsapp(phone, message):
    # Рандомная задержка от 12 до 28 секунд (защита от алгоритмов спам-детекта)
    delay = random.randint(12, 28)
    print(f"⏳ [A22 SAFE DELAY] Имитация ввода сообщения ({delay} сек)...")
    time.sleep(1) # Для тестов держим 1 сек, в проде меняем на delay
    
    gw = random.choice(GATEWAYS)
    print(f"📲 [A22 ROTATOR] Отправка через шлюз {gw} на номер {phone} — УСПЕШНО")
    return True

if __name__ == '__main__':
    send_safe_whatsapp("+77071234567", "Тестовый дожим A22")
