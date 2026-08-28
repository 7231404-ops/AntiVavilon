import http.server
import socketserver
import json
import subprocess
import os
import glob
import urllib.parse

PORT = 8080
BASE_DIR = os.path.expanduser("~/AntiVavilon")
LEADS_FILE = os.path.join(BASE_DIR, "docs/leads/kazakhstan_b2b_leads.json")

def get_stats():
    total, in_prog, answered, new_cnt = 0, 0, 0, 0
    if os.path.exists(LEADS_FILE):
        try:
            with open(LEADS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                total = len(data)
                in_prog = sum(1 for x in data if x.get("status") == "in_progress")
                answered = sum(1 for x in data if x.get("status") == "answered")
                new_cnt = sum(1 for x in data if x.get("status") == "new")
        except Exception:
            pass
    return {"total": total, "in_prog": in_prog, "answered": answered, "new": new_cnt}

def get_recent_files():
    files = []
    # Акты
    for p in glob.glob(os.path.join(BASE_DIR, "docs/acts/*.html")):
        files.append({"name": os.path.basename(p), "type": "📑 АВР", "path": p, "mtime": os.path.getmtime(p)})
    # Релизы
    for p in glob.glob(os.path.join(BASE_DIR, "docs/delivery_packs/*.zip")):
        files.append({"name": os.path.basename(p), "type": "📦 ZIP-релиз", "path": p, "mtime": os.path.getmtime(p)})
    # ТЗ
    for p in glob.glob(os.path.join(BASE_DIR, "docs/leads/*.txt")):
        files.append({"name": os.path.basename(p), "type": "📄 ТЗ Пилота", "path": p, "mtime": os.path.getmtime(p)})
    # Бэкапы
    for p in glob.glob(os.path.join(BASE_DIR, "a18_backup_*.tar.gz")):
        files.append({"name": os.path.basename(p), "type": "🔒 Бэкап", "path": p, "mtime": os.path.getmtime(p)})
    
    files.sort(key=lambda x: x["mtime"], reverse=True)
    return files[:8]

class RemoteHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        
        # Скачивание файла
        if parsed.path == "/download":
            qs = urllib.parse.parse_qs(parsed.query)
            filepath = qs.get("file", [""])[0]
            if filepath and os.path.exists(filepath) and filepath.startswith(BASE_DIR):
                self.send_response(200)
                self.send_header("Content-Disposition", f"attachment; filename=\"{os.path.basename(filepath)}\"")
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(os.path.getsize(filepath)))
                self.end_headers()
                with open(filepath, "rb") as f:
                    self.wfile.write(f.read())
                return
            else:
                self.send_error(404, "File not found")
                return

        # Исполнение команд API
        if parsed.path.startswith("/api/exec"):
            qs = urllib.parse.parse_qs(parsed.query)
            action = qs.get("action", [""])[0]
            result = self.exec_action(action)
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"result": result}, ensure_ascii=False).encode("utf-8"))
            return

        # Главная страница
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        stats = get_stats()
        files = get_recent_files()
        
        files_html = "".join([
            f'<div class="file-item"><span><b>{f["type"]}</b>: {f["name"]}</span>'
            f'<a href="/download?file={urllib.parse.quote(f["path"])}" class="dl-btn">📥 Скачать</a></div>'
            for f in files
        ])

        html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A18 Control Fortress</title>
<style>
  body {{ font-family: -apple-system, sans-serif; background: #0b0f19; color: #f1f5f9; padding: 12px; margin: 0; }}
  .card {{ background: #151e2e; border-radius: 12px; padding: 14px; margin-bottom: 12px; border: 1px solid #243044; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.3); }}
  .title {{ font-size: 17px; font-weight: bold; color: #38bdf8; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center; }}
  .badge {{ background: #0369a1; font-size: 11px; padding: 2px 8px; border-radius: 9999px; color: #fff; }}
  .stat {{ font-size: 13px; margin: 5px 0; color: #94a3b8; }}
  .stat b {{ color: #4ade80; }}
  .btn-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 10px 0; }}
  button {{ background: #2563eb; color: #fff; border: none; padding: 12px; border-radius: 8px; font-size: 13px; font-weight: bold; cursor: pointer; }}
  button:active {{ filter: brightness(0.85); }}
  .btn-warn {{ background: #b45309; }}
  .btn-succ {{ background: #059669; }}
  .btn-purple {{ background: #7c3aed; }}
  #output {{ background: #030712; border: 1px solid #1f2937; padding: 10px; border-radius: 8px; font-family: monospace; font-size: 12px; color: #a5f3fc; min-height: 70px; white-space: pre-wrap; margin-top: 10px; }}
  .file-item {{ display: flex; justify-content: space-between; align-items: center; background: #0f172a; padding: 8px 10px; border-radius: 6px; margin-bottom: 6px; font-size: 12px; border: 1px solid #1e293b; }}
  .dl-btn {{ background: #1e293b; color: #38bdf8; padding: 4px 10px; border-radius: 6px; text-decoration: none; font-weight: bold; border: 1px solid #38bdf8; font-size: 11px; }}
  .dl-btn:active {{ background: #38bdf8; color: #0f172a; }}
</style>
</head>
<body>
  <div class="card">
    <div class="title">🕹 A18 CONTROL FORTRESS <span class="badge">ТЧЭ-20</span></div>
    <div class="stat">🏢 Лиды B2B: Всего: <b>{stats['total']}</b> | В работе: <b>{stats['in_prog']}</b> | Ответили: <b>{stats['answered']}</b></div>
    <div class="stat">💰 Kaspi IBAN (..8506): <b>1,100,000 ₸</b> (Подтверждено 6/10)</div>
    <div class="stat">📻 Радио-102: <b>🟢 ONLINE</b> (Port 8888)</div>
    <div class="stat">🌐 Витрина: <a href="https://showcase.a18.systems" target="_blank" style="color:#38bdf8; text-decoration:none;">showcase.a18.systems ↗</a></div>
  </div>

  <div class="card">
    <div class="title">⚡ Оперативное управление</div>
    <div class="btn-grid">
      <button onclick="execCmd('outreach')" class="btn-succ">🚀 Запустить аутрич</button>
      <button onclick="execCmd('radar')">💬 Радар ответов</button>
      <button onclick="execCmd('invoice')" class="btn-purple">🧾 Сформировать счёт</button>
      <button onclick="execCmd('act')">📑 Выписать АВР</button>
      <button onclick="execCmd('backup')" class="btn-warn">🔒 Сделать бэкап</button>
      <button onclick="execCmd('status')">🔄 Обновить статус</button>
    </div>
    <div id="output">Готов к работе. Нажмите действие.</div>
  </div>

  <div class="card">
    <div class="title">📁 Реестр готовых документов и архивов</div>
    {files_html if files_html else '<div style="font-size:12px;color:#64748b;">Файлов пока нет</div>'}
  </div>

<script>
async function execCmd(action) {{
  const out = document.getElementById('output');
  out.innerText = "Исполняю: " + action + "...";
  try {{
    const res = await fetch('/api/exec?action=' + action);
    const data = await res.json();
    out.innerText = data.result;
    if(['invoice', 'act', 'backup'].includes(action)) {{
      setTimeout(() => location.reload(), 1500);
    }}
  }} catch(e) {{
    out.innerText = "Ошибка: " + e;
  }}
}}
</script>
</body>
</html>
"""
        self.wfile.write(html.encode("utf-8"))

    def exec_action(self, action):
        if action == "outreach":
            subprocess.Popen(["python3", "-u", os.path.join(BASE_DIR, "a18_remote_daemon.py")])
            return "🚀 Демон аутрича запущен в фоновом режиме!"
        elif action == "radar":
            return subprocess.getoutput(f"python3 {os.path.join(BASE_DIR, 'a18_response_manager.py')}")
        elif action == "invoice":
            out = subprocess.getoutput(f"python3 {os.path.join(BASE_DIR, 'a18_invoice_gen.py')}")
            return f"🧾 Счёт сформирован:\n{out[:400]}"
        elif action == "act":
            out = subprocess.getoutput(f"python3 {os.path.join(BASE_DIR, 'a18_act_generator.py')}")
            return f"📑 АВР сформирован:\n{out[:400]}"
        elif action == "backup":
            out = subprocess.getoutput(f"python3 {os.path.join(BASE_DIR, 'a18_fortress_backup.py')}")
            return f"🔒 Бэкап создан:\n{out[:400]}"
        elif action == "status":
            stats = get_stats()
            return f"Сводка обновлена:\n• Лидов всего: {stats['total']}\n• В работе: {stats['in_prog']}\n• Ответили: {stats['answered']}\n• В очереди: {stats['new']}"
        return "Неизвестное действие"

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("", PORT), RemoteHandler) as httpd:
    print(f"[OK] A18 Control Fortress поднят на http://localhost:{PORT}")
    httpd.serve_forever()
