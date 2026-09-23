import os, subprocess, json
from http.server import HTTPServer, BaseHTTPRequestHandler

class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            uptime = subprocess.getoutput("uptime -p")
            ram = subprocess.getoutput("free -m | awk '/Mem:/ {print $7}'")
            tracks = os.listdir(os.path.expanduser('~/AntiVavilon/playlist')) if os.path.exists(os.path.expanduser('~/AntiVavilon/playlist')) else []
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>AntiVavilon Control Deck</title>
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>
                    body {{ background: #0a0f1d; color: #00ffcc; font-family: monospace; padding: 20px; }}
                    .card {{ border: 1px solid #00ffcc; padding: 15px; margin-bottom: 15px; background: rgba(0,255,204,0.05); }}
                    h1 {{ color: #fff; border-bottom: 2px solid #00ffcc; }}
                    .btn {{ background: #00ffcc; color: #000; padding: 10px 15px; border: none; font-weight: bold; cursor: pointer; margin-right: 5px; }}
                </style>
            </head>
            <body>
                <h1>🛡️ ANTIVAVILON NODE v3.0</h1>
                <div class="card">
                    <h3>SYSTEM TELEMETRY</h3>
                    <p>UPTIME: {uptime}</p>
                    <p>RAM FREE: {ram} MB</p>
                    <p>NODE STATUS: ONLINE (432 Hz)</p>
                </div>
                <div class="card">
                    <h3>PLAYLIST TRACKS ({len(tracks)})</h3>
                    <ul>{"".join([f"<li>{t}</li>" for t in tracks])}</ul>
                </div>
            </body>
            </html>
            """
            self.wfile.write(html.encode('utf-8'))

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8080), DashboardHandler)
    print("🌐 Web-Dashboard запущен на http://localhost:8080")
    server.serve_forever()
