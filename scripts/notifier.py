import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from telegram_notifier import send_telegram_notification

class Notifier:
    def __init__(self, channels=None):
        """
        channels: список каналов для уведомлений, например ["telegram"]
        """
        self.channels = channels or ["telegram"]

    def notify(self, lead_id, name, phone, is_new=True, time_str=""):
        """
        Отправляет уведомления во все подключенные каналы.
        """
        results = {}
        if "telegram" in self.channels:
            results["telegram"] = send_telegram_notification(
                lead_id=lead_id,
                name=name,
                phone=phone,
                is_new=is_new,
                time_str=time_str
            )

        # Здесь можно добавить другие каналы:
        # if "email" in self.channels:
        #     results["email"] = send_email_notification(...)

        # if "sms" in self.channels:
        #     results["sms"] = send_sms_notification(...)

        return results


if __name__ == "__main__":
    # Тестовый запуск
    notifier = Notifier(channels=["telegram"])
    result = notifier.notify(
        lead_id=1001,
        name="Иванов Алексей",
        phone="+77011234567",
        is_new=True,
        time_str="2026-09-10 17:00:00 UTC"
    )
    print("[РЕЗУЛЬТАТ]", result)
