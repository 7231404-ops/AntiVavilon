import re
from .policy import TelegramAction

RE_PAID = re.compile(r"(?i)\b(сделай\s+paid|поставь\s+оплату|закрой\s+сделку|set_paid)\b|/paid")
RE_ACT = re.compile(r"(?i)\b(дай\s+акт|сделай\s+акт|выпусти\s+акт|генерация\s+акта)\b|/act")
RE_GOLD = re.compile(r"(?i)\b(сделай\s+gold|gold_status|выдай\s+gold)\b|/gold")
RE_STATUS = re.compile(r"(?i)\b(статус|инфо|проверь|срез|где)\b|/status")
RE_RECEIPT = re.compile(r"(?i)\b(чек|квитанция|скрин|скриншот)\b")

def parse_incoming_text(text: str) -> TelegramAction:
    raw = (text or "").strip()

    # 1. Приоритетное отсечение казначейских действий
    if RE_PAID.search(raw):
        return TelegramAction.PAID_REQUEST
    if RE_ACT.search(raw):
        return TelegramAction.ACT_REQUEST
    if RE_GOLD.search(raw):
        return TelegramAction.GOLD_REQUEST

    # 2. Информационные запросы
    if RE_STATUS.search(raw):
        return TelegramAction.STATUS_REQUEST

    # 3. Предоставление чека
    if RE_RECEIPT.search(raw):
        return TelegramAction.RECEIPT_SUBMITTED

    # 4. Базовое заявление на оплату
    return TelegramAction.PAYMENT_CLAIM
