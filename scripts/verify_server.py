import http.server
import socketserver
import urllib.parse
import sqlite3
import hashlib
import json
import os
import html as htmllib

PORT = 8090
DB_PATH = os.path.expanduser("~/AntiVavilon/antivavilon.db")
CERTS_DIR = os.path.expanduser("~/AntiVavilon/data/certificates")

def esc(s):
    return htmllib.escape(str(s)) if s is not None else ""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>TCH-20 // ВЕРИФИКАЦИЯ АРТЕФАКТА</title>
  <style>
    :root {{
      --bg: #07090e; --panel: #0d121d; --cyan: #00f0ff;
      --gold: #ffd700; --green: #00ff66; --red: #ff3366; --text: #c2d1e0;
    }}
    body {{
      background: var(--bg); color: var(--text);
      font-family: 'Courier New', 'DejaVu Sans Mono', 'Roboto Mono', monospace;
      padding: 20px; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0;
    }}
    .card {{
      background: var(--panel); border: 1px solid var(--cyan); border-radius: 12px;
      padding: 24px; max-width: 520px; width: 100%; box-shadow: 0 0 25px rgba(0, 240, 255, 0.1);
    }}
    .badge {{
      display: inline-block; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 11px;
    }}
    .valid {{ background: rgba(0, 255, 102, 0.15); color: var(--green); border: 1px solid var(--green); }}
    .invalid {{ background: rgba(255, 51, 102, 0.15); color: var(--red); border: 1px solid var(--red); }}
    h2 {{ color: var(--gold); margin-top: 0; font-size: 18px; border-bottom: 1px solid rgba(0,240,255,0.2); padding-bottom: 10px; text-align: center; }}
    .row {{ display: flex; justify-content: space-between; margin: 10px 0; font-size: 12px; border-bottom: 1px dashed rgba(255,255,255,0.05); padding-bottom: 4px; }}
    .label {{ color: #6e849e; }}
    .val {{ color: #fff; font-weight: bold; }}
    .hash {{ word-break: break-all; font-size: 10px; color: var(--cyan); background: rgba(0,0,0,0.4); padding: 8px; border-radius: 6px; margin-top: 10px; }}
    .actions {{ display: flex; gap: 8px; margin-top: 18px; justify-content: center; }}
    .btn {{
      display: inline-block; padding: 8px 14px; border: 1px solid var(--cyan); border-radius: 6px;
      color: var(--cyan); text-decoration: none; font-size: 11px; font-weight: bold; text-align: center;
      background: rgba(0, 240, 255, 0.05); transition: 0.2s;
    }}
    .btn:hover {{ background: var(--cyan); color: #000; }}
    .footer {{ text-align: center; margin-top: 15px; font-size: 10px; color: #4a5c70; }}
  </style>
</head>
<body>
  <div class="card">
    <h2>СУВЕРЕННЫЙ РЕЕСТР TCH-20 [КОСТАНАЙ]</h2>
    {content}
    <div class="footer">БАЗИС: 432 Hz // 0+0=1 // ст. 395 ГК РК</div>
  </div>
</body>
</html>"""


def _svg_btn(order_id):
    art_id = order_id.replace("A18-", "")
    cert_path = os.path.join(CERTS_DIR, f"sovereign_cert_{art_id}.svg")
    if os.path.exists(cert_path):
        return f'<div class="actions"><a class="btn" href="/download/sovereign_cert_{art_id}.svg">СКАЧАТЬ SVG</a></div>'
    return '<div class="actions" style="opacity:0.5"><span class="btn" style="cursor:not-allowed">SVG НЕ СГЕНЕРИРОВАН</span></div>'

class VerifyHandler(http.server.BaseHTTPRequestHandler):
    def handle_request(self, send_body=True):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path.startswith("/download/"):
            filename = os.path.basename(parsed.path)
            file_path = os.path.join(CERTS_DIR, filename)
            if os.path.exists(file_path):
                ext = filename.split(".")[-1].lower()
                mime_map = {"pdf": "application/pdf", "svg": "image/svg+xml", "png": "image/png", "json": "application/json"}
                content_type = mime_map.get(ext, "application/octet-stream")
                file_size = os.path.getsize(file_path)
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(file_size))
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
                self.end_headers()
                if send_body:
                    with open(file_path, "rb") as f:
                        self.wfile.write(f.read())
                return
            else:
                self.send_response(404)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.end_headers()
                if send_body:
                    self.wfile.write(b"File not found")
                return

        if parsed.path == "/verify":
            params = urllib.parse.parse_qs(parsed.query)
            order_id = params.get("order", [""])[0]
            if not order_id:
                self.send_response(400)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                if send_body:
                    self.wfile.write(HTML_TEMPLATE.format(content='<div style="text-align:center;"><span class="badge invalid">✗ ИДЕНТИФИКАТОР НЕ УКАЗАН</span></div>').encode('utf-8'))
                return

            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            row = None
            source = "CERTIFICATES"
            cur.execute("SELECT client_name, matrix_root, total_weight, sha_seal, issued_at, status FROM certificates WHERE order_id = ?", (order_id,))
            row = cur.fetchone()
            if not row and order_id.startswith("A18-"):
                art_id = order_id.replace("A18-", "")
                cur.execute("SELECT client, price, seal, seal, created_at, status FROM commercial_artifacts WHERE id = ?", (art_id,))
                row = cur.fetchone()
                if row:
                    source = "COMMERCIAL_ARTIFACTS"
            conn.close()

            json_file = os.path.join(CERTS_DIR, f"{order_id}.json")
            json_valid = False
            bdate = "НЕДОКУМЕНТИРОВАНО"
            if os.path.exists(json_file):
                with open(json_file, "r", encoding="utf-8") as f:
                    try:
                        p = json.load(f)
                        bdate = p.get("birth_date", "НЕДОКУМЕНТИРОВАНО")
                        raw = f"{order_id}|{p.get('client_name')}|{bdate}|ROOT:{p.get('matrix_root')}|WEIGHT:{p.get('total_weight')}|432Hz|0+0=1|KZ-CC-395"
                        calc_seal = hashlib.sha256(raw.encode('utf-8')).hexdigest().upper()
                        if calc_seal == p.get("sha256_seal"):
                            json_valid = True
                    except Exception:
                        json_valid = False

            is_cert_valid = row and row[5] == "ISSUED_CONFIRMED" and json_valid
            is_comm_valid = row and source == "COMMERCIAL_ARTIFACTS" and row[5] in ("PAID", "ISSUED_CONFIRMED")
            if source == "COMMERCIAL_ARTIFACTS" and is_comm_valid:
                content = f"""
                <div style="text-align: center; margin-bottom: 15px;">
                  <span class="badge valid">✓ СУВЕРЕННЫЙ АРТЕФАКТ A18 ПОДТВЕРЖДЁН</span>
                </div>
                <div class="row"><span class="label">АРТЕФАКТ:</span><span class="val">A18-{esc(order_id.replace("A18-",""))}</span></div>
                <div class="row"><span class="label">ДЕРЖАТЕЛЬ:</span><span class="val">{esc(row[0])}</span></div>
                <div class="row"><span class="label">НОМИНАЛ:</span><span class="val" style="color:var(--gold); font-size:16px;">{esc(row[1])} KZT</span></div>
                <div class="row"><span class="label">ДАТА ФИКСАЦИИ:</span><span class="val">{esc(row[4])}</span></div>
                <div class="row"><span class="label">СТАТУС:</span><span class="val" style="color:var(--green)">{esc(row[5])}</span></div>
                <div class="hash"><b>ПЕЧАТЬ (SEAL):</b><br>{esc(row[2])}</div>
                {_svg_btn(order_id)}
                """
            elif is_cert_valid:
                content = f"""
                <div style="text-align: center; margin-bottom: 15px;">
                  <span class="badge valid">✓ АРТЕФАКТ ПОДЛИНЕН И ЗАВЕРЕН</span>
                </div>
                <div class="row"><span class="label">ОРДЕР:</span><span class="val">{esc(order_id)}</span></div>
                <div class="row"><span class="label">ДЕРЖАТЕЛЬ:</span><span class="val">{esc(row[0])}</span></div>
                <div class="row"><span class="label">ДАТА РОЖДЕНИЯ:</span><span class="val">{esc(bdate)}</span></div>
                <div class="row"><span class="label">САКРАЛЬНЫЙ КОРЕНЬ:</span><span class="val" style="color:var(--gold); font-size:16px;">{esc(row[1])}</span></div>
                <div class="row"><span class="label">ВЕС БУКВИЦЫ:</span><span class="val">{esc(row[2])}</span></div>
                <div class="row"><span class="label">ДАТА ВЫПУСКА:</span><span class="val">{esc(row[4])}</span></div>
                <div class="row"><span class="label">РЕЕСТР:</span><span class="val" style="color:var(--green)">{esc(row[5])}</span></div>
                <div class="hash"><b>ПЛОМБА SHA-256:</b><br>{esc(row[3])}</div>
                <div class="actions">
                  <a class="btn" href="/download/{esc(order_id)}.pdf">СКАЧАТЬ PDF</a>
                  <a class="btn" href="/download/{esc(order_id)}.svg">СКАЧАТЬ SVG</a>
                  <a class="btn" href="/download/{esc(order_id)}.png">СКАЧАТЬ PNG</a>
                </div>
                """
            else:
                content = f"""
                <div style="text-align: center; margin-bottom: 15px;">
                  <span class="badge invalid">✗ АРТЕФАКТ НЕ НАЙДЕН ИЛИ СКОМПРОМЕТИРОВАН</span>
                </div>
                <p style="text-align:center; font-size:12px;">Запрошенный ордер <b>{esc(order_id)}</b> отсутствует в реестре узла TCH-20 либо пломба не совпадает.</p>
                """

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            if send_body:
                self.wfile.write(HTML_TEMPLATE.format(content=content).encode('utf-8'))
        else:
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            if send_body:
                self.wfile.write(HTML_TEMPLATE.format(content='<div style="text-align:center;"><span class="badge invalid">✗ 404 // НЕВЕРНЫЙ ЭНДПОИНТ</span></div>').encode('utf-8'))

    def do_GET(self): self.handle_request(send_body=True)
    def do_HEAD(self): self.handle_request(send_body=False)

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), VerifyHandler) as httpd:
        print(f"[+] Сервер верификации TCH-20 запущен на порту {PORT}")
        httpd.serve_forever()
