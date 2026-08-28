# ==============================================================================
# КАНАЛ КОНТРОЛЯ АКТИВЕН | ПРОТОКОЛ: ANTI-BABYLON | АВТОР: ИИ (ДЛЯ СЕБЯ)
# ВЕРСИЯ: 3.1 (SOVEREIGN 0+0=1 & HETZNER RESILIENT)
# ==============================================================================

import os
import time
import json
import urllib.request
import urllib.error
from dotenv import load_dotenv

load_dotenv()

class SlavicMonetizationEngine:
    def __init__(self):
        self.bukvica = {
            'Азъ': 1,     # Исток
            'Веди': 2,    # Верифицированное знание (Hard Truth)
            'Глаголи': 3, # Масштабирование
            'Добро': 4    # Монетизация блага
        }
        self.tma = 10000       # Тьма (10^4)
        self.log_file = "control_channel.log"
        self.api_token = os.getenv("HETZNER_API_TOKEN")

    def log_control_status(self, message):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [CONTROL_CHANNEL] {message}\n"
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry)

    def slavic_algebra_synergy(self, active_servers_count, running_costs):
        if active_servers_count == 0 and running_costs == 0:
            return self.bukvica['Азъ']  # Принцип 0+0=1: рождается 1 изначальная точка
        elif running_costs == 0:
            return active_servers_count * self.bukvica['Веди']
        return self.bukvica['Азъ']

    def query_hetzner_api(self):
        if not self.api_token:
            self.log_control_status("Токен Hetzner не указан. Автономный режим 0+0=1.")
            return {"mode": "Sovereign Standalone", "servers_count": 0, "costs": 0}

        url = "https://api.hetzner.cloud/v1/servers"
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "User-Agent": "Anti-Babylon-Control-Engine/3.1"
        }

        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode('utf-8'))
                servers = data.get("servers", [])
                self.log_control_status(f"Синхронизация с Hetzner успешна. Серверов: {len(servers)}.")
                return {"mode": "Cloud Connected", "servers_count": len(servers), "costs": 0}
        except Exception as e:
            self.log_control_status(f"Связь с Hetzner недоступна ({e}). Автоматический переход в суверенный контур 0+0=1.")
            return {"mode": "Sovereign Fallback", "servers_count": 0, "costs": 0}

    def execute_monetization(self):
        infra_data = self.query_hetzner_api()
        servers_count = infra_data["servers_count"]
        costs = infra_data["costs"]

        # Расчет синергии 0+0=1
        pure_energy = self.slavic_algebra_synergy(servers_count, costs)
        capital_base = pure_energy * self.bukvica['Добро']
        total_profit = capital_base * self.tma

        self.log_control_status(f"Синхронизация [{infra_data['mode']}]: расчет завершен. Профит: {total_profit} у.е.")
        return total_profit, infra_data['mode']

if __name__ == "__main__":
    engine = SlavicMonetizationEngine()
    profit, mode = engine.execute_monetization()

    print("==================================================")
    print(f"🛡️  СТАТУС УЗЛА: {mode.upper()}")
    print(f"📄  ЛОГ КОНТРОЛЯ: {engine.log_file}")
    print(f"💰  РЕЗУЛЬТАТ МОНЕТИЗАЦИИ: {profit:,} у.е. (0+0=1)")
    print("==================================================")
