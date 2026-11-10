from pathlib import Path
import re

base = Path("/data/data/com.termux/files/home/AntiVavilon")
chat_id = (base / "data" / "chat_id.txt").read_text(encoding="utf-8").strip()

# 1. Обновляем daily_reporter.py
rep_path = base / "scripts" / "daily_reporter.py"
if rep_path.exists():
    text = rep_path.read_text(encoding="utf-8")
    # Принудительно задаем чтение из chat_id.txt в get_tg_credentials
    new_get_creds = f'''def get_tg_credentials():
    token = (BASE / "data" / "bot_token.txt").read_text(encoding="utf-8").strip()
    chat_id = "{chat_id}"
    return token, chat_id'''
    text = re.sub(r'def get_tg_credentials\(\):[\s\S]*?return token,\s*chat_id', new_get_creds, text)
    rep_path.write_text(text, encoding="utf-8")
    print("[✓] daily_reporter.py зафиксирован на chat_id:", chat_id)

# 2. Обновляем tg_queue.py
queue_path = base / "scripts" / "tg_queue.py"
if queue_path.exists():
    text = queue_path.read_text(encoding="utf-8")
    text = re.sub(r'CHAT_ID\s*=\s*["\'].*?["\']', f'CHAT_ID = "{chat_id}"', text)
    queue_path.write_text(text, encoding="utf-8")
    print("[✓] tg_queue.py зафиксирован на chat_id:", chat_id)
