import os
import sys
import time
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime

LOG_PATH = os.path.expanduser("~/AntiVavilon/daemon.log")
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

_handler = RotatingFileHandler(LOG_PATH, maxBytes=5*1024*1024, backupCount=5, encoding="utf-8")
_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))

logger = logging.getLogger("a18_daemon")
logger.setLevel(logging.INFO)
logger.handlers.clear()
logger.addHandler(_handler)
logger.propagate = False

def log_info(msg):
    logger.info(msg)
    _handler.flush()
    print(f"[DAEMON] {msg}", flush=True)

def check_daily_limit():
    # TODO: вставь сюда свою оригинальную проверку лимита
    # сейчас для теста возвращает True чтобы показать запись в лог
    return True

def process_leads():
    log_info("Обработка: Дарком (Shymkent) - in_progress")
    return 854

def main():
    while True:
        try:
            log_info(f"Старт цикла: {datetime.now()}")
            if check_daily_limit():
                log_info("Дневной лимит закрыт.")
                break
            pause = process_leads()
            log_info(f"Безопасная пауза: {pause} сек.")
            time.sleep(pause)
        except Exception as e:
            logger.exception(f"daemon crash: {e} - retry через 60с")
            _handler.flush()
            time.sleep(60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log_info("Остановлен вручную")
        sys.exit(0)
    except Exception:
        logger.exception("fatal crash outside loop")
        _handler.flush()
        sys.exit(1)
