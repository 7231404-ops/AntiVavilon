import os
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>A18 Systems Control Panel</title>
    <style>
        body { font-family: -apple-system, monospace; background: #0f0f13; color: #e0e0e0; padding: 20px; }
        .card { background: #1a1a24; border: 1px solid #2a2a3a; padding: 15px; border-radius: 8px; margin-bottom: 15px; }
        .btn { background: #4a86e8; color: white; border: none; padding: 10px 15px; border-radius: 4px; cursor: pointer; }
        .status { color: #43d692; font-weight: bold; }
    </style>
</head>
<body>
    <h1>🎙 A18 Systems — Пульт Управления</h1>
    <div class="card">
        <h3>Статус Ноды: <span class="status">ONLINE (24/7)</span></h3>
        <p>Ядро: A18Kernel v2 | Модули: KTJ, Fuel, Finance, Executive, Visual, TelegramBot</p>
    </div>
    <div class="card">
        <h3>Быстрые Действия</h3>
        <p>Генерация радио-анонса и проверка контуров выполняется через Шину Событий.</p>
        <button class="btn" onclick="alert('Анонс запрошен через EventBus!')">Запустить Анонс Радио-102</button>
    </div>
    <div class="card">
        <h3>Готовые Медиа-Артефакты (MP4)</h3>
        <ul>
            <li><a href="#" style="color:#4a86e8">sovereign_engineer_loop.mp4</a></li>
            <li><a href="#" style="color:#4a86e8">gift_сергей_петрович_ru.mp4</a></li>
        </ul>
    </div>
</body>
</html>
"""

class A18WebHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_TEMPLATE.encode('utf-8'))

    def log_message(self, format, *args):
        pass  # Отключение лишнего лога в консоль

def run_web_panel(port=18000):
    server = HTTPServer(('0.0.0.0', port), A18WebHandler)
    print(f"[WebControl] 🌐 Веб-пульт A18 запущен на http://localhost:{port}")
    server.serve_forever()

if __name__ == "__main__":
    run_web_panel()
