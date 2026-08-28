import os, glob, json
from http.server import HTTPServer, SimpleHTTPRequestHandler
from socketserver import ThreadingMixIn

PORT = 8080
BASE_DIR = os.path.expanduser("~/AntiVavilon")

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

class RadioServerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        if self.path == "/api/playlist":
            p_dir = os.path.join(BASE_DIR, "ready_playlist")
            os.makedirs(p_dir, exist_ok=True)
            files = sorted(glob.glob(os.path.join(p_dir, "*.mp3")))
            track_list = [{"name": os.path.basename(f)} for f in files]
            data = json.dumps(track_list).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()

if __name__ == "__main__":
    server = ThreadedHTTPServer(("0.0.0.0", PORT), RadioServerHandler)
    server.serve_forever()
