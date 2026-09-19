import urllib.parse
from .config import CONFIG
from .logger import logger

def get_kaspi_pay_link(amount: int, comment: str) -> str:
    if amount <= 0:
        raise ValueError("Сумма должна быть больше нуля")
    encoded_comment = urllib.parse.quote(comment)
    link = f"https://kaspi.kz/pay/{CONFIG.kaspi_phone}?amount={amount}&comment={encoded_comment}"
    logger.info(f"KASPI_LINK | amount={amount} | comment={comment}")
    return link
