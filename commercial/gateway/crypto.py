from .config import CONFIG
from .logger import logger

def get_crypto_invoice(amount_usdt: float, seal: str) -> dict:
    if amount_usdt <= 0:
        raise ValueError("Сумма USDT должна быть больше нуля")
    invoice = {
        "network": "TRC20",
        "address": CONFIG.usdt_trc20,
        "amount": amount_usdt,
        "seal": seal,
        "uri": f"tron:{CONFIG.usdt_trc20}?amount={amount_usdt}"
    }
    logger.info(f"CRYPTO_LINK | amount={amount_usdt} | seal={seal[:16]}")
    return invoice
