import http.server
import socketserver
import subprocess
import os
import glob
import threading
import time
import json

PORT = 8767
MUSIC_DIR = os.path.expanduser('~/AntiVavilon/music')
PLAYLIST = os.path.expanduser('~/AntiVavilon/playlist.txt')

current_track_name = "Степной Резонанс (432Hz)"
stream_start_time = time.time()

def get_playlist_files():
    tracks = sorted(glob.glob(os.path.join(MUSIC_DIR, 'tracks', '*.mp3')))
    jingles = sorted(glob.glob(os.path.join(MUSIC_DIR, 'jingles', '*.mp3')))
    return tracks + jingles

def update_playlist():
    files = get_playlist_files()
    with open(PLAYLIST, 'w', encoding='utf-8') as f:
        for fpath in files:
            f.write(f"file '{fpath}'\n")

update_playlist()

clients = []
clients_lock = threading.Lock()

def streamer_engine():
    global current_track_name
    files = get_playlist_files()
    while True:
        for fpath in (files if files else ["live_stream"]):
            base_name = os.path.basename(fpath).replace('.mp3', '') if fpath != "live_stream" else "Прямой эфир"
            current_track_name = base_name.replace('_', ' ')
            
            cmd = [
                'ffmpeg', '-re', '-i', fpath if fpath != "live_stream" else PLAYLIST,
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
        time.sleep(0.5)

threading.Thread(target=streamer_engine, daemon=True).start()

class StreamHandler(http.server.BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.send_response(200)
        self.send_header('Content-Type', 'audio/mpeg')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()

    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            payload = {
                "status": "ok",
                "uptime_seconds": int(time.time() - stream_start_time),
                "listeners": len(clients)
            }
            self.wfile.write(json.dumps(payload).encode('utf-8'))
            return

        if self.path in ['/api/now', '/status']:
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            data = {
                "status": "online",
                "track": current_track_name,
                "bitrate": "128 kbps",
                "frequency": "432 Hz",
                "listeners": len(clients)
            }
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            return

        if self.path in ['/stream', '/']:
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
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
