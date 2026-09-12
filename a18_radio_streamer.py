import os
import glob
import time
import random
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

class RadioStreamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ['/stream.mp3', '/stream', '/']:
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Accept-Ranges', 'none')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
            self.send_header('Connection', 'close')
            self.end_headers()

            print(f"[RadioStreamer] 🎙 Подключился слушатель: {self.client_address[0]}")

            CHUNK_SIZE = 4096
            CHUNK_DELAY = 0.24  # 128 kbps реального времени

            try:
                while True:
                    raw_tracks = (
                        glob.glob("media/output/*.mp3") +
                        glob.glob("media/audio/*.mp3") +
                        glob.glob("media/radio/*.mp3")
                    )
                    tracks = [t for t in raw_tracks if os.path.exists(t) and os.path.getsize(t) > 1024]
                    if not tracks:
                        time.sleep(1)
                        continue

                    random.shuffle(tracks)

                    for track in tracks:
                        if not os.path.exists(track):
                            continue

                        track_name = os.path.basename(track)
                        print(f"[RadioStreamer] ▶ В эфире: {track_name}")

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

def run_radio_streamer(port=18001):
    server = ThreadingHTTPServer(('0.0.0.0', port), RadioStreamHandler)
    print(f"[RadioStreamer] 📻 Бесконечный эфир Радио-102 активен на http://localhost:{port}/stream.mp3")
    server.serve_forever()

if __name__ == "__main__":
    run_radio_streamer()
