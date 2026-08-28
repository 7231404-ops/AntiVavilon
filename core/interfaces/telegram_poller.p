"""A18 Telegram Poller: long polling Bot API с интеграцией Golden Workflow."""

import os
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path
from typing import Optional

from core.interfaces.telegram_golden_bridge import TelegramGoldenBridge
from core.observability.logger import log_event


class TelegramPoller:
    """Опрашивает Telegram Bot API и обрабатывает сообщения через Golden Workflow."""

    def __init__(
        self,
        token: Optional[str] = None,
        bridge: Optional[TelegramGoldenBridge] = None,
        offset_file: Optional[str] = None,
    ):
        self.token = token or os.environ.get("A18_TELEGRAM_BOT_TOKEN")
        if not self.token:
            raise ValueError("A18_TELEGRAM_BOT_TOKEN environment variable or token argument is required")

        self.api_base = f"https://api.telegram.org/bot{self.token}"
        self.bridge = bridge or TelegramGoldenBridge()

        # Файл для хранения offset
        if offset_file:
            self.offset_file = Path(offset_file)
        else:
            self.offset_file = Path(__file__).resolve().parent.parent.parent / "data" / "telegram_poller_offset.txt"
        self.offset_file.parent.mkdir(parents=True, exist_ok=True)

        # Загружаем offset при старте
        self.offset: int = self._load_offset()

    def _load_offset(self) -> int:
        try:
            with open(self.offset_file, "r", encoding="utf-8") as f:
                return int(f.read().strip() or 0)
        except FileNotFoundError:
            return 0
        except Exception:
            return 0

    def _save_offset(self) -> None:
        try:
            with open(self.offset_file, "w", encoding="utf-8") as f:
                f.write(str(self.offset))
        except Exception as e:
            log_event(
                event_type="TELEGRAM_POLLER_OFFSET_SAVE_ERROR",
                payload={"error": str(e)},
            )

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

        # Обновляем offset (для случая, если handle_update вызывается напрямую)
        update_id = update.get("update_id")
        if update_id is not None:
            self.offset = update_id + 1
            self._save_offset()

        # Возвращаем информацию для логов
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
                    update_id = update.get("update_id")
                    if update_id is None:
                        continue
                    # Обновляем offset перед обработкой, чтобы не потерять при ошибке
                    self.offset = update_id + 1
                    self._save_offset()
                    handled = self.handle_update(update)
                    if handled:
                        log_event(
                            event_type="TELEGRAM_UPDATE_PROCESSED",
                            payload=handled,
                            correlation_id=handled.get("comm_id", ""),
                        )
                time.sleep(interval)
            except Exception as e:
                log_event(
                    event_type="TELEGRAM_POLLER_ERROR",
                    payload={"error": str(e)},
                )
                time.sleep(5)


if __name__ == "__main__":
    poller = TelegramPoller()
    poller.poll()
