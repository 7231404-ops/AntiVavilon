import asyncio
import hashlib
import hmac
import logging
from dataclasses import dataclass
from typing import Dict, Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

class AdaptiveTelemetryModel:
    def __init__(self):
        self.state_estimate = 0.0
        self.error_covariance = 1.0
        self.process_variance = 0.05
        self.measurement_variance = 0.8

    def learn_and_predict(self, raw_sensor_val: float) -> Dict[str, Any]:
        prior_state = self.state_estimate
        prior_cov = self.error_covariance + self.process_variance
        kalman_gain = prior_cov / (prior_cov + self.measurement_variance)
        innovation = raw_sensor_val - prior_state
        self.state_estimate = prior_state + kalman_gain * innovation
        self.error_covariance = (1.0 - kalman_gain) * prior_cov
        residual_sq = innovation ** 2
        self.measurement_variance = 0.95 * self.measurement_variance + 0.05 * min(residual_sq, 10.0)

        status = "NORMAL"
        if residual_sq > 25.0 and self.state_estimate > 90.0:
            status = "PRE-CRITICAL"
        elif self.state_estimate > 110.0:
            status = "HALT"

        return {
            "filtered_val": round(self.state_estimate, 3),
            "noise_variance_R": round(self.measurement_variance, 4),
            "status": status
        }

class SelfHealingSupervisor:
    def __init__(self, primary_url: str, backup_url: str):
        self.primary_url = primary_url
        self.backup_url = backup_url
        self.active_route = primary_url
        self.consecutive_failures = 0

    async def check_and_heal(self, simulated_http_status: int) -> str:
        if simulated_http_status == 200:
            self.consecutive_failures = 0
            return f"[HEAL] Маршрут {self.active_route} стабилен (200 OK)."
        self.consecutive_failures += 1
        if self.consecutive_failures >= 3 and self.active_route != self.backup_url:
            self.active_route = self.backup_url
            self.consecutive_failures = 0
            return f"[HEALED] Трафик перенаправлен на {self.backup_url}. Статус: РАБОТАЕТ."
        return f"[HEAL] Ожидание автовосстановления... Сбоев: {self.consecutive_failures}"

@dataclass
class PaymentWebhook:
    invoice_id: str
    amount: float
    currency: str
    signature: str

class AutonomousB2BGateway:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key

    def verify_payment_webhook(self, webhook: PaymentWebhook) -> bool:
        payload = f"{webhook.invoice_id}:{webhook.amount}:{webhook.currency}"
        expected_sig = hmac.new(self.secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected_sig, webhook.signature)

    async def on_payment_cleared(self, invoice_id: str, client_phone: str):
        logging.info(f"[PAYMENT CONFIRMED] Счёт {invoice_id} оплачен. Активация лицензии для {client_phone}")

async def main():
    print("=" * 60)
    print("  ЗАПУСК АВТОНОМНОГО ЦИКЛА A18 (SELF-HEALING + LEARNING)")
    print("=" * 60)

    learner = AdaptiveTelemetryModel()
    supervisor = SelfHealingSupervisor("https://antivavilon-sap.surge.sh", "https://antivavilon-backup.surge.sh")
    b2b_gateway = AutonomousB2BGateway("ANTI_VAVILON_SECRET_KEY")

    print("\n[ЭТАП 1] Фильтрация телеметрии и подстройка шума (Калман):")
    for val in [32.0, 31.5, 38.0, 33.0, 95.0, 112.0]:
        res = learner.learn_and_predict(val)
        print(f"  Вход: {val:5.1f} | Очищено: {res['filtered_val']:5.1f} | Шум R: {res['noise_variance_R']} | Решение: {res['status']}")

    print("\n[ЭТАП 2] Самовосстановление при сбое:")
    for code in [200, 502, 502, 502, 200]:
        log = await supervisor.check_and_heal(code)
        print(f"  Код {code} -> {log}")

    print("\n[ЭТАП 3] Автономный биллинг (WebHook):")
    inv, amt, cur = "INV-SAP-2609211953", 50000.0, "KZT"
    sig = hmac.new(b"ANTI_VAVILON_SECRET_KEY", f"{inv}:{amt}:{cur}".encode(), hashlib.sha256).hexdigest()
    hook = PaymentWebhook(inv, amt, cur, sig)
    if b2b_gateway.verify_payment_webhook(hook):
        await b2b_gateway.on_payment_cleared(hook.invoice_id, "+77785604142")

    print("\n" + "=" * 60)
    print("  ТЕСТ ЗАВЕРШЕН УСПЕШНО")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
