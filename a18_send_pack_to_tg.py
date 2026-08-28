import os
import urllib.request
import urllib.parse
import mimetypes

def send_document_to_tg():
    bot_token = os.getenv("BOT_TOKEN", "")
    chat_id = os.getenv("ADMIN_CHAT_ID", os.getenv("TELEGRAM_CHAT_ID", ""))
    
    zip_path = os.path.expanduser("~/storage/downloads/A18_EXECUTIVE_PACK_KOSTANAY_2026.zip")
    if not os.path.exists(zip_path):
        zip_path = "delivery/A18_EXECUTIVE_PACK_KOSTANAY_2026.zip"

    if not os.path.exists(zip_path):
        print(f"[Sender Error] Архив не найден. Сначала выполните: python3 a18_export_client_zip.py")
        return

    print(f"\n📦 [Telegram Sender] Подготовка к отправке: {zip_path}")
    caption = "🏛️ Официальный Исполнительный Пакет Решений A18 Systems для АО «НК «ҚТЖ» (Костанай 2026)"

    if bot_token and chat_id:
        url = f"https://api.telegram.org/bot{bot_token}/sendDocument"
        boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
        
        with open(zip_path, 'rb') as f:
            file_data = f.read()

        body = bytearray()
        body.extend(f'--{boundary}\r\n'.encode('utf-8'))
        body.extend(f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode('utf-8'))
        body.extend(f'--{boundary}\r\n'.encode('utf-8'))
        body.extend(f'Content-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode('utf-8'))
        body.extend(f'--{boundary}\r\n'.encode('utf-8'))
        body.extend(f'Content-Disposition: form-data; name="document"; filename="A18_EXECUTIVE_PACK_KOSTANAY_2026.zip"\r\n'.encode('utf-8'))
        body.extend(f'Content-Type: application/zip\r\n\r\n'.encode('utf-8'))
        body.extend(file_data)
        body.extend(f'\r\n--{boundary}--\r\n'.encode('utf-8'))

        req = urllib.request.Request(url, data=body)
        req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status == 200:
                    print("✅ Архив успешно отправлен в Telegram!")
        except Exception as e:
            print(f"[Sender Error] Ошибка отправки в Telegram: {e}")
    else:
        print("[Sender Info] BOT_TOKEN или CHAT_ID не указаны в .env. Архив готов к локальной отправке из папки Загрузки.")

if __name__ == "__main__":
    send_document_to_tg()
