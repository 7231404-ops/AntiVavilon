#!/usr/bin/env python3
from pathlib import Path
from dotenv import load_dotenv

# Загружаем .env из корня проекта
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(ENV_PATH, override=True)

class Paths:
    BASE = BASE_DIR
    DATA = BASE_DIR / "data"
    MUSIC = BASE_DIR / "music"
    LOGS = BASE_DIR / "logs"
    RUN = BASE_DIR / "run"
    PROPOSALS = BASE_DIR / "proposals"
    
    DB = DATA / "mustang_depot.db"
    
    @classmethod
    def ensure_dirs(cls):
        for p in [cls.DATA, cls.MUSIC, cls.LOGS, cls.RUN, cls.PROPOSALS]:
            p.mkdir(parents=True, exist_ok=True)

# Инициализируем папки при импорте модуля
Paths.ensure_dirs()
