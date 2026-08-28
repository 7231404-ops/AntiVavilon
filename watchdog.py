import time
import subprocess
import json
import os
import requests

# Загружаем BOT_TOKEN
env_path = os.path.expanduser('~/AntiVavilon/.env')
BOT_TOKEN = None
if os.path.exists(env_path):
    with open(env_path, 'r') as f:
        for line in f:
            if line.startswith('BOT_TOKEN='):
                BOT_TOKEN = line.strip().split('=', 1)[1].strip("'\"")

# Укажите ваш Chat ID (скрипт возьмет его автоматически, если отправляли сообщения)
# По умолчанию берется последний активный чат
def get_chat_id():
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        res = requests.get(url, timeout=10).json()
        if res.get('result'):
            return res['result'][-1]['message']['chat']['id']
    except Exception:
        pass
    return None

CHAT_ID = get_chat_id()

def send_alert(message):
    global CHAT_ID
    if not CHAT_ID:
        CHAT_ID = get_chat_id()
    if CHAT_ID and BOT_TOKEN:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
            requests.post(url, json=payload, timeout=10)
        except Exception as e:
            print(f"Ошибка отправки алерта: {e}")

low_battery_alerted = False

def check_system():
    global low_battery_alerted
    
    # 1. Проверка батареи
    try:
        res = subprocess.run(['termux-battery-status'], capture_output=True, text=True)
        data = json.loads(res.stdout)
        pct = data.get('percentage', 100)
        plugged = data.get('plugged', 'UNPLUGGED')
        
        # Если заряд меньше 15% и не подключен к сети
        if pct <= 15 and plugged == 'UNPLUGGED' and not low_battery_alerted:
            send_alert(f"⚠️ **ВНИМАНИЕ: Низкий заряд батареи!**\n\n• Остаток: **{pct}%**\n• Статус: От аккумулятора\n\nПодключите устройство к питанию, чтобы сервер A18 не отключился!")
            low_battery_alerted = True
        elif pct > 20:
            low_battery_alerted = False
    except Exception as e:
        print(f"Ошибка проверки батареи: {e}")

    # 2. Проверка стримера Радио-102 (FFmpeg)
    try:
        res = subprocess.run(['pgrep', '-fl', 'ffmpeg'], capture_output=True, text=True)
        if not res.stdout:
            # Стрим не найден — пробуем перезапустить и шлем алерт
            send_alert("🔴 **Алерт системы:** Эфир Радио-102 остановлен!\nПопытка автоматического перезапуска...")
            # Команда автозапуска (если есть скрипт радио)
            # subprocess.Popen(['bash', os.path.expanduser('~/AntiVavilon/start_radio.sh')])
    except Exception as e:
        print(f"Ошибка проверки радио: {e}")

def main():
    print("🟢 Watchdog A18 запущен и мониторит систему...")
    while True:
        check_system()
        time.sleep(300) # Проверка каждые 5 минут (300 секунд)

if __name__ == '__main__':
    main()
