import os, sys, uuid, urllib.request

CONFIG_PATH = os.path.expanduser("~/.tg_config")
VIDEO_PATH = os.path.expanduser("~/AntiVavilon/shorts_a18_bard.mp4")

if not os.path.exists(VIDEO_PATH):
    print(f"[!] Файл {VIDEO_PATH} пока не готов. Дождитесь завершения FFmpeg.")
    sys.exit(1)

token, chat_id = None, None
if os.path.exists(CONFIG_PATH):
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("TG_BOT_TOKEN="):
                token = line.strip().split("=", 1)[1].strip('"\'')
            elif line.startswith("TG_CHAT_ID="):
                chat_id = line.strip().split("=", 1)[1].strip('"\'')

if not token or not chat_id or "ВАШ_" in token:
    print("[!] Ошибка: проверьте TG_BOT_TOKEN и TG_CHAT_ID в ~/.tg_config")
    sys.exit(1)

caption = (
    "⚡️ БОЕВОЙ SHORTS: РАДИО-102 & ЦУП ТЕРЕМОК\n\n"
    "• Несущая частота: 432 Гц [Славянский строй]\n"
    "• Суб-бас: 108 Гц\n"
    "• Алгоритмический вектор: 0 + 0 = 1\n"
    "• Витрина узла: https://a854d78371c493.lhr.life\n\n"
    "📻 Контур Давыдова в строю."
)

boundary = uuid.uuid4().hex
url = f"https://api.telegram.org/bot{token}/sendVideo"

body = bytearray()

def add_field(name, value):
    body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode('utf-8'))

add_field('chat_id', chat_id)
add_field('caption', caption)
add_field('supports_streaming', 'true')

body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="video"; filename="shorts_bard.mp4"\r\nContent-Type: video/mp4\r\n\r\n'.encode('utf-8'))
with open(VIDEO_PATH, 'rb') as f:
    body.extend(f.read())
body.extend(f'\r\n--{boundary}--\r\n'.encode('utf-8'))

req = urllib.request.Request(url, data=body)
req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')

print("[*] Передача боевого Shorts в Telegram API...")
try:
    with urllib.request.urlopen(req, timeout=90) as resp:
        result = resp.read().decode('utf-8')
        if '"ok":true' in result:
            print("[OK] Боевой ролик успешно выгружен в Telegram!")
        else:
            print(f"[!] Ответ API: {result}")
except Exception as e:
    print(f"[!] Ошибка отправки: {e}")
