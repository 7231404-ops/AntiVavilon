import os
import json
import glob
from http.server import SimpleHTTPRequestHandler, HTTPServer

BASE_DIR = os.path.expanduser("~/AntiVavilon")
PORT = 8888

class A18PublicHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path in ["/", "/index.html"]:
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            
            tracks = [os.path.basename(f) for f in glob.glob(os.path.join(BASE_DIR, "media/radio/*.*"))]
            tracks_html = "".join([f"<li>🎵 {t}</li>" for t in tracks])

            html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>A18 SYSTEMS • Sovereign Hub</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #090d16; color: #e2e8f0; margin: 0; padding: 20px; text-align: center; }}
        .card {{ background: #131b2e; border: 1px solid #1e293b; border-radius: 16px; max-width: 540px; margin: 20px auto; padding: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
        .brand {{ font-size: 26px; font-weight: 900; color: #38bdf8; letter-spacing: 2px; }}
        .badge {{ display: inline-block; background: #065f46; color: #34d399; font-size: 11px; font-weight: bold; padding: 4px 12px; border-radius: 20px; margin-top: 8px; }}
        audio {{ width: 100%; margin: 20px 0; border-radius: 30px; }}
        ul {{ text-align: left; background: #0b1120; padding: 15px 30px; border-radius: 10px; font-size: 13px; color: #94a3b8; list-style-type: none; }}
        li {{ margin-bottom: 8px; }}
        .footer {{ font-size: 12px; color: #64748b; margin-top: 20px; }}
    </style>
</head>
<body>
    <div class="card">
        <div class="brand">A18 SYSTEMS</div>
        <div class="badge">🟢 LIVE BROADCAST • KOSTANAY NODE</div>
        <h3 style="margin-top: 20px; color: #f8fafc;">📻 Радио-102 • Суверенный Эфир</h3>
        <audio controls autoplay loop>
            <source src="/media/radio/sovereign_engineer_loop.mp3" type="audio/mp3">
            Ваш браузер не поддерживает аудио.
        </audio>
        <div style="font-size: 12px; color: #38bdf8; font-weight: bold; margin-bottom: 8px;">Плейлист ротации:</div>
        <ul>{tracks_html}</ul>
        <div class="footer">
            Давыдов Сергей Петрович • AntiVavilon OS 2026<br>
            г. Костанай, Республика Казахстан
        </div>
    </div>
</body>
</html>"""
            self.wfile.write(html.encode("utf-8"))
        else:
            super().do_GET()

if __name__ == "__main__":
    os.chdir(BASE_DIR)
    server = HTTPServer(("0.0.0.0", PORT), A18PublicHandler)
    print(f"🚀 [PUBLIC HUB] Запущен на порту {PORT}")
    server.serve_forever()
