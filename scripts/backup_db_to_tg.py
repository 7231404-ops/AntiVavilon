import sqlite3, os, sys, datetime, urllib.request

src_db = os.path.expanduser('~/AntiVavilon/antivavilon.db')
backup_dir = os.path.expanduser('~/AntiVavilon/backups')
os.makedirs(backup_dir, exist_ok=True)

stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup_file = os.path.join(backup_dir, f"antivavilon_hot_{stamp}.db")

src = sqlite3.connect(src_db)
dst = sqlite3.connect(backup_file)
with dst:
    src.backup(dst)
dst.close()
src.close()

sys.path.insert(0, os.path.expanduser('~/AntiVavilon'))
try:
    import sheriff_controller
    token = getattr(sheriff_controller, 'BOT_TOKEN', None) or getattr(sheriff_controller, 'TOKEN', None)
    chat_id = getattr(sheriff_controller, 'ADMIN_ID', None) or getattr(sheriff_controller, 'MASTER_ID', None) or getattr(sheriff_controller, 'CHAT_ID', None)
except Exception:
    token, chat_id = None, None

if not token and os.path.exists(os.path.expanduser('~/AntiVavilon/bot_token.txt')):
    with open(os.path.expanduser('~/AntiVavilon/bot_token.txt')) as f:
        token = f.read().strip()
if not chat_id and os.path.exists(os.path.expanduser('~/AntiVavilon/admin_chat.id')):
    with open(os.path.expanduser('~/AntiVavilon/admin_chat.id')) as f:
        chat_id = f.read().strip()

if token and chat_id and os.path.exists(backup_file):
    token = token.strip()
    chat_id = str(chat_id).strip()
    boundary = f"----A18Boundary{stamp}"
    url = f"https://api.telegram.org/bot{token}/sendDocument"

    with open(backup_file, 'rb') as bf:
        file_bytes = bf.read()

    body = (
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n"
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"caption\"\r\n\r\n"
        f"💾 Резервная копия SQLite (WAL Safe)\n"
        f"📅 Время: {stamp}\n"
        f"📦 Размер: {len(file_bytes)/1024:.1f} KB\r\n"
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"document\"; filename=\"antivavilon_{stamp}.db\"\r\n"
        f"Content-Type: application/x-sqlite3\r\n\r\n"
    ).encode('utf-8') + file_bytes + f"\r\n--{boundary}--\r\n".encode('utf-8')

    req = urllib.request.Request(
        url,
        data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"База данных успешно доставлена в Telegram: {backup_file}")
    except Exception as e:
        print(f"Ошибка доставки: {e}")
else:
    print("Не удалось определить реквизиты Telegram.")
