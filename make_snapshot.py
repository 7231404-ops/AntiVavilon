import os, sys, tarfile, requests

BASE_DIR = os.path.expanduser('~/AntiVavilon')
ARCHIVE_PATH = os.path.expanduser('~/a18_code_snapshot.tar.gz')

# Загрузка из .env
env_dict = {}
env_path = os.path.join(BASE_DIR, '.env')
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            if '=' in line:
                k, v = line.strip().split('=', 1)
                env_dict[k] = v

TOKEN = env_dict.get('BOT_TOKEN')
CHAT_ID = env_dict.get('CHAT_ID')

if not TOKEN or not CHAT_ID:
    sys.exit(1)

with tarfile.open(ARCHIVE_PATH, "w:gz") as tar:
    for root, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__', 'venv', 'runtime', 'build')]
        for file in files:
            if file.endswith(('.py', '.sh', '.sql', '.yml', '.json', '.env')):
                full_path = os.path.join(root, file)
                arcname = os.path.relpath(full_path, BASE_DIR)
                tar.add(full_path, arcname=arcname)

url = f"https://api.telegram.org/bot{TOKEN}/sendDocument"
caption = "🛡 **A18 AUTO CODE SNAPSHOT (23:00)**\n_Автоматический ночной дамп системы._"

try:
    with open(ARCHIVE_PATH, 'rb') as doc:
        requests.post(url, data={'chat_id': CHAT_ID, 'caption': caption, 'parse_mode': 'Markdown'}, files={'document': doc})
finally:
    if os.path.exists(ARCHIVE_PATH):
        os.remove(ARCHIVE_PATH)
