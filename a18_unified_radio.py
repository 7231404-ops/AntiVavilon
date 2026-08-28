import os
import glob
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

HTML_PLAYER = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Радио-102 & A18 Systems</title>
    <style>
        body { font-family: -apple-system, sans-serif; background: #0c0d14; color: #fff; text-align: center; padding: 25px 15px; margin: 0; }
        .card { background: #181926; border: 1px solid #2d2f45; border-radius: 16px; padding: 25px; max-width: 440px; margin: 0 auto; box-shadow: 0 8px 24px rgba(0,0,0,0.5); }
        .title { font-size: 26px; font-weight: bold; margin-bottom: 5px; color: #64b5f6; }
        .subtitle { font-size: 13px; color: #9fa8da; margin-bottom: 20px; }
        .player-box { background: #232538; padding: 20px; border-radius: 12px; margin-bottom: 20px; }
        audio { width: 100%; height: 50px; outline: none; margin-top: 10px; }
        .status { display: inline-block; background: #1b5e20; color: #a5d6a7; padding: 6px 14px; border-radius: 20px; font-size: 12px; font-weight: bold; margin-bottom: 15px; }
        .info-list { text-align: left; font-size: 13px; color: #b0bec5; line-height: 1.6; background: #13141f; padding: 15px; border-radius: 8px; }
    </style>
</head>
<body>
    <div class="card">
        <div class="status">● ПРЯМОЙ ЭФИР 24/7 (ONLINE)</div>
        <div class="title">🎙 РАДИО-102</div>
        <div class="subtitle">AntiVavilon OS • Костанайский Цифровой Узел</div>

        <div class="player-box">
            <p style="margin:0 0 10px 0; font-size:14px; color:#e0e0e0;"><b>Нажмите Play для прослушивания:</b></p>
            <audio controls autoplay>
                <source src="/stream.mp3" type="audio/mpeg">
                Ваш браузер не поддерживает аудио.
            </audio>
        </div>

        <div class="info-list">
            <b>Состояние ноды:</b><br>
            • Узел КТЖ Костанай-1: Активен (ROI 3.5M ₸)<br>
            • Mustang Депо: Капитализация 20.4M ₸<br>
            • Ядро: A18Kernel v2 (Async Pub/Sub)<br>
            • Дикторы: DmitryNeural (RU) / AigulNeural (KK)
        </div>
    </div>
</body>
</html>
"""

class UnifiedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ['/', '/index.html']:
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_PLAYER.encode('utf-8'))

        elif self.path in ['/stream.mp3', '/stream']:
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
            self.send_header('Connection', 'close')
            self.end_headers()

            print(f"[RadioStreamer] 🎙 Слушатель подключился: {self.client_address[0]}")

            CHUNK_SIZE = 4096
            CHUNK_DELAY = 0.24

            try:
                while True:
                    tracks = sorted(glob.glob("media/output/*.mp3") + glob.glob("media/audio/*.mp3"))
                    if not tracks:
                        time.sleep(1)
                        continue

                    for track in tracks:
                        if not os.path.exists(track):
                            continue
                        print(f"[RadioStreamer] ▶ В эфире: {os.path.basename(track)}")
                        with open(track, 'rb') as f:
                            while True:
                                chunk = f.read(CHUNK_SIZE)
                                if not chunk:
                                    break
                                self.wfile.write(chunk)
                                self.wfile.flush()
                                time.sleep(CHUNK_DELAY)
            except (ConnectionResetError, BrokenPipeError):
                print(f"[RadioStreamer] ⏹ Слушатель отключился: {self.client_address[0]}")
            except Exception as e:
                print(f"[RadioStreamer Error] {e}")
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass

def run_server(port=18000):
    server = ThreadingHTTPServer(('0.0.0.0', port), UnifiedHandler)
    print(f"[A18 Systems] 🌐 Единый веб-пульт и Радио-102 запущены на http://127.0.0.1:{port}")
    server.serve_forever()

if __name__ == "__main__":
    run_server()
