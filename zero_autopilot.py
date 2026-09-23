"""
Скрипт: zero_autopilot.py
Каталог: ~/AntiVavilon/
Назначение: Автоматическая отправка видео и дашборда клиентам через Telethon.
Работает напрямую с базой данных SQLite через модуль leads_repository.
"""

import argparse
import asyncio
import logging
import os
import sys
import requests
from telethon import TelegramClient
from telethon.errors import (
    ChatWriteForbiddenError,
    PeerFloodError,
    UserDeactivatedError,
    UserPrivacyRestrictedError,
    UserRestrictedError,
)

# Подключаем локальный репозиторий SQLite
sys.path.append(os.path.expanduser('~/AntiVavilon'))
import leads_repository as repo

# Настройка логирования
LOG_FILE = os.path.expanduser('~/AntiVavilon/autopilot.log')
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("Autopilot")


def load_env() -> dict:
    """Загружает токены и параметры из файла .env."""
    env_path = os.path.expanduser('~/AntiVavilon/.env')
    config = {}
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    k, v = line.strip().split('=', 1)
                    config[k] = v.strip('"\'')
    return config


async def main():
    # Парсер аргументов командной строки
    parser = argparse.ArgumentParser(description="Автопилот рассылки на базе SQLite")
    parser.add_argument("--limit", type=int, default=1, help="Количество контактов за один запуск")
    parser.add_argument("--delay", type=int, default=20, help="Пауза между отправками в секундах")
    parser.add_argument("--cooldown", type=int, default=24, help="Кулдаун в часах перед повторным касанием")
    args = parser.parse_args()

    config = load_env()
    api_id = config.get("TELEGRAM_API_ID")
    api_hash = config.get("TELEGRAM_API_HASH")
    bot_token = config.get("TELEGRAM_TOKEN")
    chat_id = config.get("CHAT_ID")

    if not api_id or not api_hash:
        logger.error("В .env не найдены TELEGRAM_API_ID или TELEGRAM_API_HASH")
        return

    video_file = os.path.expanduser('~/AntiVavilon/tch20_demo.mp4')

    # Получаем контакты из SQLite с учётом лимита из аргументов
    leads_to_process = repo.get_leads_to_process(limit=args.limit, cooldown_hours=args.cooldown)

    if not leads_to_process:
        logger.info("ℹ️ Нет контактов, готовых к отправке (все обработаны или находятся на кулдауне).")
        return

    logger.info("🚀 СТАРТ ИМПУЛЬСА (SQLite): К обработке %d контакт(ов)...", len(leads_to_process))

    mini_app_url = "https://antivavilon-sap.surge.sh/executive_summary.html"
    caption_text = (
        "Добрый день! Подготовили наглядную демонстрацию работы автономного контура телеметрии (ТЧ-20):\n\n"
        "📌 Исключает бумажные журналы и человеческий фактор.\n"
        "📌 Фиксирует вибрации, температуры и прижим в реальном времени.\n"
        "📌 Предотвращает простои (эффект до 1 000 000 ₸ за смену).\n\n"
        f"📊 Интерактивный расчет потерь для вашего парка: {mini_app_url}\n\n"
        "Готовы развернуть пилотный стенд на вашей площадке за 24 часа. Сориентировать по условиям?"
    )

    client = TelegramClient('antivavilon_user', int(api_id), api_hash)
    await client.start()

    for idx, lead in enumerate(leads_to_process, start=1):
        lead_id = lead["id"]
        company = lead["company"]
        tg_nick = lead["telegram_nick"]

        logger.info("[%d/%d] Отправка клиенту %s (@%s)...", idx, len(leads_to_process), company, tg_nick)

        try:
            entity = await client.get_input_entity(tg_nick)

            # Отправка видео или текстового сообщения
            if os.path.exists(video_file):
                await client.send_file(entity, video_file, caption=caption_text)
                logger.info("✅ ВИДЕО + ДАШБОРД отправлены клиенту %s (@%s)", company, tg_nick)
            else:
                await client.send_message(entity, caption_text)
                logger.info("⚠️ ТЕКСТ + ДАШБОРД отправлены клиенту %s (@%s)", company, tg_nick)

            # Фиксация успеха в SQLite
            repo.update_lead_status(lead_id, "sent_ok")

            # Уведомление в служебный Telegram-чат
            if bot_token and chat_id:
                notify = f"🤖 **АВТОПИЛОТ (SQLite):** Доставлено для **{company}** (@{tg_nick})"
                requests.post(
                    f"https://api.telegram.org/bot{bot_token}/sendMessage",
                    json={"chat_id": chat_id, "text": notify, "parse_mode": "Markdown"},
                    timeout=10
                )

            # Пауза перед следующим контактом, если их несколько
            if idx < len(leads_to_process):
                await asyncio.sleep(args.delay)

        except (ChatWriteForbiddenError, UserPrivacyRestrictedError, UserRestrictedError) as priv_err:
            logger.warning("⛔ Приватность пользователя ограничена (@%s): %s", tg_nick, priv_err)
            repo.update_lead_status(lead_id, "failed_privacy")

        except UserDeactivatedError:
            logger.warning("🚫 Аккаунт удалён в Telegram: @%s", tg_nick)
            repo.update_lead_status(lead_id, "not_found")

        except ValueError as val_err:
            logger.warning("🔍 Контакт не найден (@%s): %s", tg_nick, val_err)
            repo.update_lead_status(lead_id, "not_found")

        except PeerFloodError:
            logger.error("🛑 Превышен лимит запросов Telegram (PeerFloodError). Экстренная остановка!")
            repo.update_lead_status(lead_id, "failed_flood")
            break

        except Exception as unk_err:
            logger.error("⚠️ Непредвиденная ошибка для @%s: %s", tg_nick, unk_err)
            repo.update_lead_status(lead_id, "failed_other")

    await client.disconnect()
    logger.info("Импульс автопилота успешно завершён.")


if __name__ == '__main__':
    asyncio.run(main())
