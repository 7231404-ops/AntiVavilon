import os
import sys
import time
import json
import logging
import urllib.request
import urllib.error
from pathlib import Path

from .policy import TelegramAction
from .boundary_adapter import TelegramBoundaryAdapter, TelegramBoundaryError
from .parser import parse_incoming_text

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("telegram_poller_v2")

PID_DIR = Path(__file__).resolve().parent.parent / "var" / "run"
PID_DIR.mkdir(parents=True, exist_ok=True)
PID_FILE = PID_DIR / "tch20_telegram_poller.pid" 

def acquire_pid():
    if PID_FILE.exists():
        try:
            old_pid = int(PID_FILE.read_text().strip())
            # Проверяем, жив ли процесс
            os.kill(old_pid, 0)
            logger.error(f"POLLER ALREADY RUNNING with PID {old_pid}. Terminating.")
            sys.exit(1)
        except (OSError, ValueError):
            PID_FILE.unlink(missing_ok=True)

    PID_FILE.write_text(str(os.getpid()))

def release_pid():
    PID_FILE.unlink(missing_ok=True)

def get_bot_token() -> str:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        env_file = Path(".env")
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                if line.startswith("TELEGRAM_BOT_TOKEN="):
                    token = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN не задан ни в окружении, ни в .env!")
        sys.exit(1)
    return token

class TelegramPoller:
    def __init__(self, token: str):
        self.token = token
        self.api_url = f"https://api.telegram.org/bot{token}"
        self.adapter = TelegramBoundaryAdapter()
        self.last_update_id = 0

    def send_message(self, chat_id: int, text: str):
        url = f"{self.api_url}/sendMessage"
        payload = json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                pass
        except Exception as exc:
            logger.error(f"Не удалось отправить ответ в chat_id {chat_id}: {exc}")

    def get_updates(self) -> list:
        url = f"{self.api_url}/getUpdates?offset={self.last_update_id + 1}&timeout=20"
        req = urllib.request.Request(url)
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("ok"):
                    return data.get("result", [])
        except (urllib.error.URLError, TimeoutError, ConnectionResetError, OSError) as exc:
            logger.warning(f"Временный сбой сети getUpdates (повтор через 3с): {exc}")
            time.sleep(3)
        except Exception as exc:
            logger.error(f"Неожиданная ошибка getUpdates: {exc}")
            time.sleep(3)
        return []

    def handle_message(self, message: dict):
        chat_id = message.get("chat", {}).get("id")
        text = message.get("text", "") or message.get("caption", "")
        if not chat_id or not text:
            return

        action = parse_incoming_text(text)

        # Выделяем order_id из текста (например, "ORD-..." или "/status ORD-...")
        words = text.split()
        order_id = None
        for word in words:
            clean = word.strip(",.:;!?")
            if clean.upper().startswith("ORD-"):
                order_id = clean.upper()
                break

        if not order_id:
            self.send_message(
                chat_id,
                "Укажите номер заказа в формате ORD-XXXXXX для фиксации заявки или проверки статуса."
            )
            return

        # 1. Попытки вызвать казначейские действия блокируются на уровне адаптера
        if action in {TelegramAction.PAID_REQUEST, TelegramAction.ACT_REQUEST, TelegramAction.GOLD_REQUEST}:
            self.send_message(
                chat_id,
                f"Запрос {action.value} отклонен. "
                "Казначейские операции и выпуск актов через Telegram запрещены регламентом безопасности."
            )
            return

        # 2. Проверка статуса (Read Only)
        if action == TelegramAction.STATUS_REQUEST:
            from core.db import get_conn
            with get_conn() as conn:
                row = conn.execute("SELECT stage, amount_kzt FROM orders WHERE order_id=?", (order_id,)).fetchone()
                if not row:
                    self.send_message(chat_id, f"Заказ {order_id} не найден.")
                else:
                    self.send_message(chat_id, f"Заказ: {order_id}\nСтатус: {row['stage']}\nСумма: {row['amount_kzt']} KZT")
            return

        # 3. Фиксация заявки на оплату (только PAYMENT_PENDING_VERIFICATION)
        if action in {TelegramAction.PAYMENT_CLAIM, TelegramAction.RECEIPT_SUBMITTED}:
            try:
                res = self.adapter.submit_claim(action, order_id, text)
                self.send_message(
                    chat_id,
                    f"Заявление по заказу {order_id} принято в обработку.\n"
                    f"Статус переведён в: {res['stage']}\n\n"
                    "Ожидается подтверждение по независимому банковскому каналу (Evidence Gate). Это ещё НЕ оплата."
                )
            except TelegramBoundaryError as exc:
                self.send_message(chat_id, f"Ошибка фиксации заявки: {exc}")

    def run(self):
        logger.info("Telegram Poller v2 запущен. Boundary: READ_ONLY / CLAIM_ONLY.")
        try:
            while True:
                updates = self.get_updates()
                for update in updates:
                    self.last_update_id = max(self.last_update_id, update["update_id"])
                    if "message" in update:
                        self.handle_message(update["message"])
        finally:
            release_pid()

def main():
    acquire_pid()
    token = get_bot_token()
    poller = TelegramPoller(token)
    poller.run()

if __name__ == "__main__":
    main()
