import re
from typing import Tuple, List

class GatewayConfig:
    def __init__(self):
        # Укажите реальные реквизиты при боевом запуске
        self.kaspi_phone = "87071234567"
        self.usdt_trc20 = "TYD9yZ3L7XzB6Q4w8vE1mN2kP3rS4tU5vW"

    def is_ready(self) -> Tuple[bool, List[str]]:
        errs = []
        if not re.match(r"^87\d{9}$", self.kaspi_phone):
            errs.append("Kaspi phone must match pattern ^87\\d{9}$")
        if not re.match(r"^T[a-zA-Z0-9]{33}$", self.usdt_trc20):
            errs.append("USDT TRC20 must match pattern ^T[a-zA-Z0-9]{33}$")
        return len(errs) == 0, errs

CONFIG = GatewayConfig()
