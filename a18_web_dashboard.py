#!/usr/bin/env python3
import http.server
import socketserver
import json
import os
import urllib.parse

PORT = 8085
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")
ACTS_DIR = os.path.join(BASE_DIR, "acts")

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ["/", "/index.html"]:
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            
            data = {"facts": [], "loss_zones": [], "meta": {}}
            if os.path.exists(REPORT_FILE):
                try:
                    with open(REPORT_FILE, "r", encoding="utf-8") as f:
                        data = json.load(f)
                except Exception:
                    pass
            
            facts = data.get("facts", [])
            losses = data.get("loss_zones", [])
            total_loss = sum(float(l.get("financial_damage_kzt", 0)) for l in losses)
            fee = total_loss * 0.15
            root_hash = facts[-1].get("hash", "Н/Д")[:24] + "..." if facts else "Н/Д"

            rows_html = ""
            for idx, fact in enumerate(reversed(facts[-5:])):
                loss = losses[-(idx+1)] if idx < len(losses) else {}
                damage = float(loss.get("financial_damage_kzt", 0))
                rows_html += f"""
                <tr>
                    <td style="padding:10px; border-bottom:1px solid #334155;"><b>{fact.get('id')}</b></td>
                    <td style="padding:10px; border-bottom:1px solid #334155;">{fact.get('type')}</td>
                    <td style="padding:10px; border-bottom:1px solid #334155; color:#94a3b8;">{loss.get('title', 'Фиксация')}</td>
                    <td style="padding:10px; border-bottom:1px solid #334155; text-align:right; color:#ef4444; font-weight:bold;">{damage:,.2f} KZT</td>
                    <td style="padding:10px; border-bottom:1px solid #334155; text-align:center;">
                        <a href="/act?id={fact.get('id')}" target="_blank" style="color:#38bdf8; text-decoration:none; font-weight:bold;">[АКТ]</a>
                    </td>
                </tr>
                """

            html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A18.SYSTEMS | СУВЕРЕННЫЙ УЗЕЛ ТЧ-20</title>
<style>
  body {{ margin:0; padding:20px; background:#060913; color:#e2e8f0; font-family:'Courier New', monospace; }}
  .card {{ background:#0f172a; border:1px solid #1e293b; border-radius:8px; padding:20px; margin-bottom:20px; }}
  .grid {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap:15px; }}
  .val {{ font-size:24px; font-weight:bold; margin-top:5px; }}
  .green {{ color:#10b981; }}
  .red {{ color:#ef4444; }}
  .blue {{ color:#38bdf8; }}
  table {{ width:100%; border-collapse:collapse; margin-top:10px; font-size:13px; }}
  th {{ text-align:left; padding:10px; background:#1e293b; color:#94a3b8; }}
  .btn {{ background:#0284c7; color:#fff; border:none; padding:10px 18px; border-radius:5px; font-weight:bold; cursor:pointer; text-decoration:none; display:inline-block; }}
</style>
</head>
<body>
  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
    <div>
      <div style="font-size:20px; font-weight:bold; color:#38bdf8;">A18.SYSTEMS • ДЕПО КОСТАНАЙ (ТЧ-20)</div>
      <div style="font-size:12px; color:#64748b;">АВТОНОМНЫЙ ПАТРУЛЬНЫЙ УЗЕЛ • СТАТУС: ONLINE (101%)</div>
    </div>
    <div>
      <a href="/act?id={facts[-1].get('id') if facts else '001'}" target="_blank" class="btn">ПЕЧАТЬ ПОСЛЕДНЕГО АКТА ↗</a>
    </div>
  </div>

  <div class="grid">
    <div class="card">
      <div style="color:#94a3b8; font-size:12px;">ПРЕДОТВРАЩЕННЫЙ УЩЕРБ</div>
      <div class="val red">{total_loss:,.2f} KZT</div>
    </div>
    <div class="card">
      <div style="color:#94a3b8; font-size:12px;">КАЗНА УЗЛА (15% SUCCESS FEE)</div>
      <div class="val green">{fee:,.2f} KZT</div>
    </div>
    <div class="card">
      <div style="color:#94a3b8; font-size:12px;">ФАКТОВ В РЕЕСТРЕ</div>
      <div class="val blue">{len(facts)} шт.</div>
    </div>
    <div class="card">
      <div style="color:#94a3b8; font-size:12px;">КОРЕНЬ ЦЕПИ SHA-256</div>
      <div style="font-size:13px; margin-top:10px; word-break:break-all; color:#cbd5e1;">{root_hash}</div>
    </div>
  </div>

  <div class="card">
    <div style="font-weight:bold; margin-bottom:10px; color:#f8fafc;">ПОСЛЕДНИЕ СОБЫТИЯ ТЕЛЕМЕТРИИ (АВТО-ИНГЕСТ)</div>
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>ТИП</th>
          <th>ОПИСАНИЕ И ЛОКАЦИЯ</th>
          <th style="text-align:right;">УЩЕРБ</th>
          <th style="text-align:center;">ДОКУМЕНТ</th>
        </tr>
      </thead>
      <tbody>
        {rows_html}
      </tbody>
    </table>
  </div>
</body>
</html>"""
            self.wfile.write(html.encode("utf-8"))

        elif parsed.path == "/act":
            params = urllib.parse.parse_qs(parsed.query)
            act_id = params.get("id", ["EV-006"])[0]
            if not act_id.startswith("ACT-"):
                act_file = os.path.join(ACTS_DIR, f"ACT-{act_id}.html")
            else:
                act_file = os.path.join(ACTS_DIR, f"{act_id}.html")
            
            if os.path.exists(act_file):
                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                with open(act_file, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(f"Акт {act_id} не найден".encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

class ReusableServer(socketserver.TCPServer):
    allow_reuse_address = True

if __name__ == "__main__":
    with ReusableServer(("", PORT), DashboardHandler) as httpd:
        print(f"Веб-экран A18 запущен на порту {PORT}")
        httpd.serve_forever()
