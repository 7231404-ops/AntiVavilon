#!/bin/bash

# 1. Обновляем radio_streamer.py с вырезанными метатегами фиксированной длительности
cat << 'PYEOF' > ~/AntiVavilon/radio_streamer.py
import http.server
import socketserver
import subprocess
import os
import glob
import threading
import time

PORT = 8767
MUSIC_DIR = os.path.expanduser('~/AntiVavilon/music')
PLAYLIST = os.path.expanduser('~/AntiVavilon/playlist.txt')

def update_playlist():
    files = glob.glob(os.path.join(MUSIC_DIR, 'tracks', '*.mp3')) + \
            glob.glob(os.path.join(MUSIC_DIR, 'jingles', '*.mp3'))
    with open(PLAYLIST, 'w', encoding='utf-8') as f:
        for fpath in sorted(files):
            f.write(f"file '{fpath}'\n")

update_playlist()

clients = []
clients_lock = threading.Lock()

def streamer_engine():
    while True:
        # -write_xing 0 и -id3v2_version 0 убирают фиксированные секунды (0:20), делая поток бесконечным
        cmd = [
            'ffmpeg', '-re', '-f', 'concat', '-safe', '0', '-stream_loop', '-1',
            '-i', PLAYLIST,
            '-vn', '-c:a', 'libmp3lame', '-b:a', '128k', '-ar', '44100', '-ac', '2',
            '-write_xing', '0', '-id3v2_version', '0',
            '-f', 'mp3', 'pipe:1'
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        
        while True:
            chunk = proc.stdout.read(4096)
            if not chunk:
                break
            with clients_lock:
                dead = []
                for c in clients:
                    try:
                        c.wfile.write(chunk)
                        c.wfile.flush()
                    except Exception:
                        dead.append(c)
                for d in dead:
                    clients.remove(d)
        proc.kill()
        time.sleep(1)

threading.Thread(target=streamer_engine, daemon=True).start()

class StreamHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/stats':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            with clients_lock:
                cnt = len(clients)
            self.wfile.write(f'{{"active_listeners": {max(1, cnt)}, "period": "LIVE"}}'.encode())
            return

        if self.path in ['/stream', '/']:
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            with clients_lock:
                clients.append(self)

            try:
                while True:
                    time.sleep(1)
            except Exception:
                pass

class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

if __name__ == '__main__':
    socketserver.TCPServer.allow_reuse_address = True
    server = ThreadedServer(('0.0.0.0', PORT), StreamHandler)
    server.serve_forever()
PYEOF

# 2. Обновляем страницу в a18_server_8888.py с авто-рестартом плеера
python3 -c "
import os, re
path = os.path.expanduser('~/AntiVavilon/a18_server_8888.py')
if os.path.exists(path):
    with open(path, 'r', encoding='utf-8') as f:
        code = f.read()
    
    # Внедряем JS-обработчик бесконечного стрима
    live_script = '''
    <script>
    const player = document.querySelector('audio');
    if (player) {
        player.addEventListener('ended', () => {
            player.src = '/stream?t=' + new Date().getTime();
            player.play();
        });
        player.addEventListener('pause', () => {
            if (player.currentTime >= player.duration - 0.5) {
                player.src = '/stream?t=' + new Date().getTime();
                player.play();
            }
        });
    }
    </script>
    </body>'''
    if 'player.addEventListener' not in code:
        code = code.replace('</body>', live_script)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(code)
"

# 3. Перезапуск служб
pkill -9 -f "radio_streamer.py"
pkill -9 -f "ffmpeg"
pkill -9 -f "a18_server_8888.py"

python3 ~/AntiVavilon/radio_streamer.py > /dev/null 2>&1 &
python3 ~/AntiVavilon/a18_server_8888.py > /dev/null 2>&1 &
echo "🚀 Бесконечный эфир без стоп-таймеров запущен!"
