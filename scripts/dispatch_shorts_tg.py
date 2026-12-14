#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "AntiVavilon"))
import a18_tg_media

import os as _os; from pathlib import Path as _P
TOKEN = _os.getenv("TELEGRAM_BOT_TOKEN") or (_P(__file__).resolve().parents[1] / "data/bot_token.txt").read_text().strip() if (_P(__file__).resolve().parents[1] / "data/bot_token.txt").exists() else (_P("data/bot_token.txt").read_text().strip() if _P("data/bot_token.txt").exists() else "")
CHAT_ID = "1853566764"

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cap = sys.argv[2] if len(sys.argv) > 2 else "Трансляция медиапотока A18 (432 Гц)"
        a18_tg_media.send_video(TOKEN, CHAT_ID, sys.argv[1], cap)
    else:
        print("Использование: python3 scripts/dispatch_shorts_tg.py <видео> [подпись]")
