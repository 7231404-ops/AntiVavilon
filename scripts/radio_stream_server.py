#!/usr/bin/env python3
"""HTTP-сервер для онлайн-вещания радио (синхронизирован с эфиром)."""
import os, time, re, json, subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from datetime import datetime, timedelta
from urllib.parse import urlsplit

BASE = Path.home() / "AntiVavilon"
AUDIO_FILE = BASE / "content" / "radio" / "03_radio_client_ru.mp3"
SCHEDULE_FILE = BASE / "content" / "audio" / "schedule.json"
LOG_FILE = BASE / "logs" / "stream_server.log"
PORT = 8000
BROADCAST_HOURS = [8, 12, 18]


def log(msg):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def get_current_broadcast_start():
    now = datetime.now()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    candidates = []
    for day_offset in (0, -1):
        base = today + timedelta(days=day_offset)
        for h in BROADCAST_HOURS:
            start = base.replace(hour=h, minute=5)
            if start <= now:
                candidates.append(start)
    return max(candidates) if candidates else now


def get_audio_duration():
    try:
        r = subprocess.check_output(
            f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{AUDIO_FILE}"',
            shell=True
        ).decode().strip()
        return float(r)
    except Exception:
        return 1740


def get_stream_offset():
    start = get_current_broadcast_start()
    elapsed = (datetime.now() - start).total_seconds()
    duration = get_audio_duration()
    return int(elapsed % duration), int(duration)


HTML_PAGE = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Радио-102 Костанай — Онлайн</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
background:linear-gradient(135deg,#0a0e1a,#1a1f35);color:#fff;min-height:100vh;
display:flex;align-items:center;justify-content:center;padding:20px}
.card{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);
border-radius:24px;padding:40px;max-width:420px;width:100%;text-align:center;
backdrop-filter:blur(20px);box-shadow:0 20px 60px rgba(0,0,0,.5)}
.badge{display:inline-block;background:#e11d48;color:#fff;padding:6px 16px;
border-radius:20px;font-size:12px;font-weight:700;letter-spacing:1px;
margin-bottom:20px;animation:pulse 2s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.6}}
h1{font-size:32px;margin-bottom:8px}
.subtitle{color:#94a3b8;font-size:14px;margin-bottom:30px}
.logo{width:100px;height:100px;background:linear-gradient(135deg,#3b82f6,#8b5cf6);
border-radius:50%;margin:0 auto 30px;display:flex;align-items:center;
justify-content:center;font-size:48px;animation:spin 8s linear infinite}
@keyframes spin{from{transform:rotate(0)}to{transform:rotate(360deg)}}
audio{width:100%;margin:20px 0;border-radius:12px}
.info{background:rgba(0,0,0,.3);border-radius:12px;padding:16px;
margin-top:20px;font-size:13px;color:#94a3b8}
.info b{color:#fff}
.status{color:#10b981;margin-top:10px}
</style></head><body>
<div class="card">
<div class="badge">● В ЭФИРЕ</div>
<div class="logo">📻</div>
<h1>Радио-102</h1>
<div class="subtitle">Костанай — городская волна</div>
<audio id="player" controls preload="none">
<source src="/stream" type="audio/mpeg">Ваш браузер не поддерживает аудио.</audio>
<div class="info">
<div style="font-size:16px;color:#fff;margin-bottom:8px" id="now-playing">📻 Сейчас играет: <b>—</b></div>
<div id="next-block" style="color:#94a3b8;margin-bottom:12px;font-size:13px">Далее: —</div>
<div id="countdown" style="color:#10b981;margin-bottom:12px;font-size:13px;font-weight:600;display:none"></div>
<div style="border-top:1px solid rgba(255,255,255,.1);padding-top:12px;font-size:12px;color:#94a3b8">
  <div style="margin-bottom:6px"><b style="color:#fff">Расписание эфиров</b></div>
  <div>08:05 — Утренний выпуск</div>
  <div>12:05 — Дневной выпуск</div>
  <div>18:05 — Вечерний выпуск</div>
</div>
<div style="margin-top:12px">Эфир с <b id="start-time">--:--</b></div>
<div class="status" id="status">Загрузка…</div>
</div></div>
<script>
const p = document.getElementById('player');
const statusEl = document.getElementById('status');

p.addEventListener('play', () => statusEl.textContent = '▶ Играет');
p.addEventListener('playing', () => statusEl.textContent = '▶ Играет');
p.addEventListener('canplay', () => statusEl.textContent = '▶ Играет');
p.addEventListener('pause', () => statusEl.textContent = '⏸ Пауза');
p.addEventListener('waiting', () => statusEl.textContent = '⏳ Буферизация…');
p.addEventListener('error', () => statusEl.textContent = '⚠ Ошибка потока');

function updateInfo(){
  fetch('/info').then(r=>r.json()).then(d=>{
    document.getElementById('start-time').textContent = d.start_time || '--:--';
    const np = document.getElementById('now-playing');
    if (d.current_block) {
      np.innerHTML = '📻 Сейчас играет: <b>' + d.current_block + '</b>';
    } else {
      np.innerHTML = '📻 Сейчас играет: <b>—</b>';
    }
    const nb = document.getElementById('next-block');
    nb.textContent = d.next_block ? ('Далее: ' + d.next_block) : '';
    const cd = document.getElementById('countdown');
    if (typeof d.seconds_to_next_block === 'number' && d.next_block) {
      window._countdownEnd = Date.now() + d.seconds_to_next_block * 1000;
      cd.style.display = 'block';
    } else {
      cd.style.display = 'none';
      window._countdownEnd = null;
    }
  }).catch(()=>{});
}

// Локальный тикер: обновляет "Через X мин Y сек" каждую секунду
setInterval(() => {
  const cd = document.getElementById('countdown');
  if (!cd || !window._countdownEnd) return;
  const left = Math.max(0, Math.floor((window._countdownEnd - Date.now()) / 1000));
  if (left <= 0) { cd.textContent = 'Смена блока…'; return; }
  const m = Math.floor(left / 60);
  const s = left % 60;
  cd.textContent = m > 0
    ? `Через ${m} мин ${s.toString().padStart(2,'0')} сек`
    : `Через ${s} сек`;
}, 1000);
updateInfo();
setInterval(updateInfo, 30000);
</script></body></html>
"""


class RadioHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args): pass

    def do_GET(self):
        if urlsplit(self.path).path in ("/", "/index.html"):
            data = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if urlsplit(self.path).path == "/info":
            offset, dur = get_stream_offset()
            start = get_current_broadcast_start()
            cur, nxt = get_current_block(offset)
            seconds_to_next = None
            if nxt and "start" in nxt:
                seconds_to_next = max(0, int(nxt["start"] - offset))
            info = {
                "offset_sec": offset,
                "duration_sec": dur,
                "start_time": start.strftime("%H:%M"),
                "now": datetime.now().strftime("%H:%M:%S"),
                "current_block": cur["name"] if cur else None,
                "next_block": nxt["name"] if nxt else None,
                "seconds_to_next_block": seconds_to_next,
            }
            data = json.dumps(info, ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if urlsplit(self.path).path == "/stream":
            self._serve_stream()
            return

        self.send_error(404)

    def do_HEAD(self):
        if urlsplit(self.path).path == "/stream":
            if not AUDIO_FILE.exists():
                self.send_error(503)
                return
            file_size = AUDIO_FILE.stat().st_size
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(file_size))
            self.send_header("Cache-Control", "no-cache, no-store")
            self.end_headers()
        elif urlsplit(self.path).path in ("/", "/index.html", "/info"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8" if urlsplit(self.path).path != "/info" else "application/json")
            self.send_header("Content-Length", "0")
            self.end_headers()
        else:
            self.send_error(404)

    def _serve_stream(self):
        if not AUDIO_FILE.exists():
            self.send_error(503, "Stream not available")
            return
        offset, _ = get_stream_offset()
        file_size = AUDIO_FILE.stat().st_size
        start_byte = offset * 16 * 1024
        if start_byte >= file_size:
            start_byte = 0
        range_header = self.headers.get("Range")
        if range_header:
            m = re.match(r"bytes=(\d+)-(\d*)", range_header)
            if m:
                start_byte = int(m.group(1))
                end_byte = int(m.group(2)) if m.group(2) else file_size - 1
            else:
                start_byte, end_byte = 0, file_size - 1
        else:
            end_byte = file_size - 1
        length = end_byte - start_byte + 1
        self.send_response(206 if range_header else 200)
        self.send_header("Content-Type", "audio/mpeg")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-cache, no-store")
        if range_header:
            self.send_header("Content-Range", f"bytes {start_byte}-{end_byte}/{file_size}")
        self.end_headers()
        chunk_size = 16 * 1024
        with open(AUDIO_FILE, "rb") as f:
            f.seek(start_byte)
            remaining = length
            while remaining > 0:
                chunk = f.read(min(chunk_size, remaining))
                if not chunk: break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                remaining -= len(chunk)




def get_current_block(offset_sec):
    """Читает schedule.json и находит текущий + следующий блок (с гарантированным кольцевым fallback)."""
    import json as _json
    if not SCHEDULE_FILE.exists():
        return {"name": "Эфирный блок"}, None
    try:
        data = _json.loads(SCHEDULE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"name": "Эфирный блок"}, None
    blocks = data.get("blocks", [])
    if not blocks:
        return {"name": "Эфирный блок"}, None

    total_dur = blocks[-1].get("end", 0)
    if total_dur > 0:
        offset_sec = offset_sec % total_dur

    current = None
    nxt = None
    for i, b in enumerate(blocks):
        if b["start"] <= offset_sec < b["end"]:
            current = b
            nxt = blocks[i + 1] if i + 1 < len(blocks) else blocks[0]
            break

    if not current:
        current = blocks[-1]
        nxt = blocks[0]

    return current, nxt

def main():
    log(f"[*] Radio Stream Server on port {PORT}")
    log(f"[*] Audio: {AUDIO_FILE}")
    if not AUDIO_FILE.exists():
        log(f"[!] Файл не найден: {AUDIO_FILE}")
    server = HTTPServer(("0.0.0.0", PORT), RadioHandler)
    log(f"[✓] Слушаю http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("[*] Остановлен")


if __name__ == "__main__":
    main()
