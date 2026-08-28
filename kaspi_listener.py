import subprocess
import json
import re
import os
import sys

sys.path.append(os.path.expanduser('~/AntiVavilon'))
from auto_settle import settle_lead

def check_notifications():
    try:
        # Запрашиваем уведомления Android через Termux API
        result = subprocess.run(['termux-notification-list'], capture_output=True, text=True)
        if result.returncode != 0 or not result.stdout.strip():
            return

        notifications = json.loads(result.stdout)
        for n in notifications:
            title = n.get('title', '')
            content = n.get('content', '')
            text = f"{title} {content}"

            # Проверяем триггеры Kaspi Pay / Банка
            if "Kaspi" in text or "Поступление" in text or "Перевод" in text:
                # Ищем сумму (например: 1 500 000 или 1500000)
                amounts = re.findall(r'(\d[\d\s]*\d|\d+)\s*₸', text)
                if amounts:
                    clean_amount = float(amounts[0].replace(' ', ''))
                    print(f"🔔 [KASPI PUSH DETECTED] Обнаружена оплата на сумму: {clean_amount:,.2f} ₸")
                    
                    # Если сумма совпадает с КТЖ Депо (1.5M)
                    if clean_amount == 1500000:
                        settle_lead("КТЖ Депо", 1500000)
                    else:
                        settle_lead("Клиент Kaspi", clean_amount)

    except Exception as e:
        pass

if __name__ == '__main__':
    check_notifications()
