import socket
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

HTML = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Радио-102 & A18 Systems</title>
    <style>
        body { font-family: -apple-system, sans-serif; background: #10101a; color: #fff; text-align: center; padding: 25px 15px; margin: 0; }
        .box { background: #1a1a2b; border: 1px solid #2e2e48; border-radius: 16px; padding: 20px; max-width: 420px; margin: auto; box-shadow: 0 8px 20px rgba(0,0,0,0.6); }
        .status { color: #4CAF50; font-weight: bold; font-size: 13px; margin-bottom: 10px; }
        audio { width: 100%; margin-top: 10px; }
        .btn { display: block; background: #1e88e5; color: #fff; padding: 12px; border-radius: 8px; text-decoration: none; margin: 10px 0; font-weight: bold; font-size: 14px; }
    </style>
</head>
<body>
    <div class="box">
        <div class="status">● СТАТУС: ОНЛАЙН (A18 Kernel v2)</div>
        <h2 style="margin: 5px 0; color: #64b5f6;">🎙 РАДИО-102</h2>
        <p style="color: #90a4ae; font-size: 13px;">Костанайский цифровой узел вещания</p>
        
        <div style="background: #24243b; padding: 15px; border-radius: 10px; margin: 15px 0;">
            <p style="margin: 0 0 5px 0; font-size: 14px;"><b>Плеер Эфира (Джинглы и анонсы):</b></p>
            <audio controls autoplay>
                <source src="/media/output/sovereign_engineer_loop.mp3" type="audio/mpeg">
                <source src="/media/output/radio_announcement.mp3" type="audio/mpeg">
                Ваш браузер не поддерживает аудио.
            </audio>
        </div>

        <p style="font-size: 14px; margin-top: 20px;"><b>Готовые Медиа-Артефакты:</b></p>
        <a class="btn" href="/media/output/sovereign_engineer_loop.mp4" target="_blank">🎬 Открыть MP4 Ролик</a>
        <a class="btn" href="/media/output/gift_сергей_петрович_ru.mp4" target="_blank">🎁 Открыть Видео-Подарок</a>
        <a class="btn" style="background: #37474f;" href="/media/output/system_passport_a18.json" target="_blank">📄 Паспорт Системы (JSON)</a>
    </div>
</body>
</html>
"""

class CustomHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path in ['/', '/index.html']:
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML.encode('utf-8'))
        else:
            super().do_GET()

if __name__ == "__main__":
    local_ip = get_ip()
    port = 8080
    server = HTTPServer(("0.0.0.0", port), CustomHandler)
    print(f"\n[A18 Systems] 🚀 СЕРВЕР УСПЕШНО ЗАПУЩЕН!")
    print(f"👉 Ссылка 1: http://127.0.0.1:{port}")
    print(f"👉 Ссылка 2: http://localhost:{port}")
    print(f"👉 Ссылка 3 (Wi-Fi): http://{local_ip}:{port}\n")
    server.serve_forever()
