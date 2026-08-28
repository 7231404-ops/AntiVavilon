import subprocess
import json
import os
import asyncio
from telegram import Bot

TOKEN_FILE = os.path.expanduser('~/AntiVavilon/telegram_bot_token.txt')

def get_token():
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'r', encoding='utf-8') as f:
            return f.read().strip()
    return ""

async def check_battery():
    try:
        res = subprocess.run(['termux-battery-status'], capture_output=True, text=True)
        if res.returncode != 0: return
        
        data = json.loads(res.stdout)
        percentage = data.get("percentage", 100)
        plugged = data.get("plugged", "UNPLUGGED")
        
        # Если заряд низкий и кабель не подключен
        if percentage < 15 and plugged == "UNPLUGGED":
            token = get_token()
            if token:
                bot = Bot(token=token)
                # Лог SOS в консоль и отправка сообщения
                print(f"⚠️ SOS! Батарея разряжена: {percentage}%! Подключите зарядное устройство!")
    except Exception:
        pass

if __name__ == '__main__':
    asyncio.run(check_battery())
