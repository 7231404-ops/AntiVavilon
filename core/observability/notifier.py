"""A18 Observability: лёгкий Webhook-информер.

Отправляет JSON-уведомления через Telegram Bot API или любой webhook.
Если webhook не настроен, только логирует факт уведомления.
"""

import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from core.observability.logger import log_event


def _get_env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


def notify_workflow_result(payload: dict) -> None:
    """Отправляет уведомление о результате Golden Workflow.

    :param payload: словарь с полями comm_id, task_closed, verification_result, reason
    """
    enabled = _get_env_bool("A18_WEBHOOK_ENABLED", False)
    if not enabled:
        log_event(
            event_type="WEBHOOK_DISABLED",
            payload=payload,
        )
        return

    webhook_url = os.getenv("A18_WEBHOOK_URL")
    if not webhook_url:
        # Если URL не задан, но включено, пытаемся использовать Telegram Bot API
        token = os.getenv("A18_TELEGRAM_BOT_TOKEN")
        chat_id = os.getenv("A18_TELEGRAM_CHAT_ID")
        if not token or not chat_id:
            log_event(
                event_type="WEBHOOK_MISCONFIGURED",
                payload=payload,
            )
            return
        webhook_url = f"https://api.telegram.org/bot{token}/sendMessage"

    # Формируем сообщение
    if payload.get("task_closed"):
        text = "✅ Golden Workflow завершён успешно."
    else:
        reason = payload.get("verification_reason", "unknown")
        text = f"❌ Golden Workflow не прошёл верификацию: {reason}"

    # Для Telegram sendMessage нужны параметры chat_id и text.
    # Для универсального webhook будем отправлять JSON с payload.
    try:
        if "api.telegram.org" in webhook_url:
            data = {
                "chat_id": os.getenv("A18_TELEGRAM_CHAT_ID", ""),
                "text": text,
            }
            data_encoded = urllib.parse.urlencode(data).encode("utf-8")
            req = urllib.request.Request(webhook_url, data=data_encoded)
        else:
            data = {"event": "workflow_result", "payload": payload, "text": text}
            data_encoded = json.dumps(data).encode("utf-8")
            req = urllib.request.Request(
                webhook_url,
                data=data_encoded,
                headers={"Content-Type": "application/json"},
            )

        with urllib.request.urlopen(req, timeout=5) as resp:
            status = resp.status
        log_event(
            event_type="WEBHOOK_SENT",
            payload={"status": status, "comm_id": payload.get("comm_id")},
        )
    except Exception as e:
        log_event(
            event_type="WEBHOOK_ERROR",
            payload={"error": str(e), "comm_id": payload.get("comm_id")},
        )
