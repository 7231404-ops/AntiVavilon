import os
import requests
from dotenv import load_dotenv

load_dotenv('/data/data/com.termux/files/home/AntiVavilon/.env')

def get_network_nodes():
    """Сбор токенов всех подчиненных ботов"""
    return {k: v for k, v in os.environ.items() if k.endswith("_TOKEN") and k != "TELEGRAM_BOT_TOKEN"}

def network_status_text() -> str:
    """Формирование отчета по состоянию 37 ботов для ядра Mustang v3.5"""
    nodes = get_network_nodes()
    if not nodes:
        return "⚠️ **Аудит сети:** Подчиненные токены не найдены в `.env`."
    
    report = ["📡 **A18.SYSTEMS | СТАТУС КОНТУРА (37 БОТОВ)**\n"]
    online_count = 0
    total_count = len(nodes)
    
    for name, token in nodes.items():
        url = f"https://api.telegram.org/bot{token}/getWebhookInfo"
        try:
            resp = requests.get(url, timeout=3)
            if resp.status_code == 200:
                data = resp.json()
                pending = data.get("result", {}).get("pending_update_count", 0)
                report.append(f"🟢 `{name}`: ONLINE (Очередь: {pending})")
                online_count += 1
            else:
                report.append(f"🔴 `{name}`: HTTP {resp.status_code}")
        except Exception:
            report.append(f"🔥 `{name}`: OFFLINE")
            
    report.append(f"\n📊 **Итог:** Активно {online_count} из {total_count} узлов.")
    return "\n".join(report)
