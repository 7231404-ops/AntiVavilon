"""A18 Telegram Poller: long polling Bot API с интеграцией Golden Workflow."""

import os
import json
import time
import urllib.request
import urllib.parse
from typing import Optional

from core.interfaces.telegram_golden_bridge import TelegramGoldenBridge


class TelegramPoller:
    """Опрашивает Telegram Bot API и обрабатывает сообщения через Golden Workflow."""

    def __init__(self, token: Optional[str] = None, bridge: Optional[TelegramGoldenBridge] = None):
        self.token = token or os.environ.get("A18_TELEGRAM_BOT_TOKEN")
        if not self.token:
            raise ValueError("A18_TELEGRAM_BOT_TOKEN environment variable or token argument is required")
        self.api_base = f"https://api.telegram.org/bot{self.token}"
        self.bridge = bridge or TelegramGoldenBridge()
        self.offset: int = 0

    def _call_api(self, method: str, params: dict) -> dict:
        url = f"{self.api_base}/{method}"
        data = urllib.parse.urlencode(params).encode("utf-8")
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def get_updates(self, timeout: int = 30) -> list[dict]:
        params = {
            "offset": self.offset,
            "timeout": timeout,
        }
        result = self._call_api("getUpdates", params)
        return result.get("result", [])

    def send_message(self, chat_id: int, text: str) -> dict:
        return self._call_api("sendMessage", {
            "chat_id": chat_id,
            "text": text,
        })

    def handle_update(self, update: dict) -> Optional[dict]:
        """Обрабатывает одно обновление и отправляет ответ."""
        message = update.get("message")
        if not message:
            return None

        chat_id = message.get("chat", {}).get("id")
        text = message.get("text", "")
        if not text or not chat_id:
            return None

        # Прогоняем через Golden Workflow
        result = self.bridge.handle_message(text, source="telegram")
        reply = result.get("reply", "")

        # Отправляем ответ
        self.send_message(chat_id, reply)

        return {
            "chat_id": chat_id,
            "comm_id": result.get("comm_id"),
            "verification_result": result.get("verification_result"),
            "reply": reply,
        }

    def poll(self, interval: int = 1) -> None:
        """Запускает бесконечный цикл опроса."""
        print("A18 Telegram Poller started.")
        while True:
            try:
                updates = self.get_updates()
                for update in updates:
                    self.offset = update["update_id"] + 1
                    handled = self.handle_update(update)
                    if handled:
                        print(f"Processed update: {handled}")
                time.sleep(interval)
            except Exception as e:
                print(f"Poller error: {e}")
                time.sleep(5)


if __name__ == "__main__":
    poller = TelegramPoller()
    poller.poll()
