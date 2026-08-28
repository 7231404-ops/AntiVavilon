import os
import glob
import time
import socket
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

PORT = 8080

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

def get_tracks():
    tracks = []
    if os.path.exists("clean_music/broadcast_ready.mp3"):
        tracks.append("clean_music/broadcast_ready.mp3")
    tracks.extend(sorted(glob.glob("ready_playlist/*.mp3")))
    if not tracks:
        tracks.extend(glob.glob("media/*.mp3"))
        tracks.extend(glob.glob("*.mp3"))
    return [os.path.abspath(t) for t in tracks if os.path.exists(t)]

class StreamHandler(BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, socket.error):
            pass

    def do_GET(self):
        if self.path.startswith('/stream'):
            try:
                self.send_response(200)
                self.send_header('Content-Type', 'audio/mpeg')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                self.send_header('Connection', 'keep-alive')
                self.send_header('Pragma', 'no-cache')
                self.end_headers()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, socket.error):
                return

            CHUNK_SIZE = 4096
            DELAY = CHUNK_SIZE / 16000.0  # Скорость 128 kbps

            while True:
                tracks = get_tracks()
                if not tracks:
                    time.sleep(1)
                    continue

                client_disconnected = False
                for track in tracks:
                    try:
                        with open(track, 'rb') as f:
                            while True:
                                chunk = f.read(CHUNK_SIZE)
                                if not chunk:
                                    break
                                self.wfile.write(chunk)
                                time.sleep(DELAY)
                    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, socket.error):
                        client_disconnected = True
                        break
                    except Exception:
                        break

                if client_disconnected:
                    break
        else:
            try:
                self.send_response(200)
                self.send_header('Content-Type', 'text/plain; charset=utf-8')
                self.end_headers()
                self.wfile.write(b"AntiVavilon Radio Engine // OK\n")
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, socket.error):
                pass

    def log_message(self, format, *args):
        return

if __name__ == '__main__':
    server = ThreadedHTTPServer(('0.0.0.0', PORT), StreamHandler)
    print(f"[*] Энергоэффективный вещатель запущен на порту {PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
