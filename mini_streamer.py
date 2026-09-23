import http.server
import socketserver
import os
import glob
import time

PORT = 1517
DIRECTORY = os.path.expanduser("~/storage/downloads")

class StreamHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        files = sorted(glob.glob(os.path.join(DIRECTORY, "*_432hz.mp3")))
        if not files:
            self.send_error(404, "No 432Hz tracks found")
            return
        
        self.send_response(200)
        self.send_header("Content-type", "audio/mpeg")
        self.send_header("Transfer-Encoding", "chunked")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        
        try:
            while True:
                for track in files:
                    with open(track, "rb") as f:
                        while chunk := f.read(16384):
                            # Chunked transfer encoding
                            self.wfile.write(f"{len(chunk):X}\r\n".encode() + chunk + b"\r\n")
                            time.sleep(0.08)
        except (BrokenPipeError, ConnectionResetError):
            pass

class ReusableServer(socketserver.TCPServer):
    allow_reuse_address = True

if __name__ == "__main__":
    with ReusableServer(("127.0.0.1", PORT), StreamHandler) as httpd:
        print(f"[+] Радио-102 автономно вещает на порту {PORT}")
        httpd.serve_forever()
