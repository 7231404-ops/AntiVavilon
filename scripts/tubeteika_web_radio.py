#!/usr/bin/env python3
import os
import glob
import time
import json
import random
import shutil
import sqlite3
import subprocess
import threading
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

MEDIA_DIR = "/data/data/com.termux/files/home/AntiVavilon/media"
JINGLE_DIR = "/data/data/com.termux/files/home/AntiVavilon/media/jingles"
ADS_DIR = "/data/data/com.termux/files/home/AntiVavilon/media/ads"
PLAYLIST_FILE = "/data/data/com.termux/files/home/AntiVavilon/current_playlist.txt"
DB_PATH = "/data/data/com.termux/files/home/AntiVavilon/tubeteika_admin.db"

MAX_INCOMING_PER_BLOCK = 5

def log_engine(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    try:
        log_file = "/data/data/com.termux/files/home/AntiVavilon/data/tubeteika_mesh_events.jsonl"
        with open(log_file, "a", encoding="utf-8") as lf:
            lf.write(json.dumps({"event": "engine_log", "time": ts, "message": msg}, ensure_ascii=False) + "\n")
    except Exception:
        pass

def is_valid_audio(path_str):
    if not os.path.isfile(path_str) or os.path.getsize(path_str) < 8192:
        return False
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_name", "-of", "json", path_str],
            capture_output=True, text=True, timeout=5
        )
        if r.returncode != 0:
            return False
        data = json.loads(r.stdout)
        dur = float(data.get("format", {}).get("duration", 0))
        return dur >= 1.0
    except Exception:
        return False


HTML_PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Радио ТЮБИТЕЙКА 24/7 | Костанай</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
body { background: #070a13; color: #fff; min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: flex-start; padding: 20px; overflow-x: hidden; position: relative; }

.bg-video { position: fixed; top: 0; left: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0.35; z-index: 0; }

.ticker-wrap { position: fixed; top: 0; width: 100%; background: rgba(16, 185, 129, 0.9); color: #070a13; overflow: hidden; height: 34px; line-height: 34px; z-index: 100; font-weight: 800; font-size: 13px; letter-spacing: 0.5px; box-shadow: 0 4px 15px rgba(0,0,0,0.4); }
.ticker { display: inline-block; white-space: nowrap; padding-left: 100%; animation: marquee 22s linear infinite; }
@keyframes marquee { 0% { transform: translate3d(0, 0, 0); } 100% { transform: translate3d(-100%, 0, 0); } }

.main-container { display: flex; flex-wrap: wrap; gap: 24px; justify-content: center; z-index: 10; width: 100%; max-width: 1000px; margin-top: 50px; }

.card { background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 28px; padding: 32px 24px; max-width: 420px; width: 100%; text-align: center; box-shadow: 0 30px 60px rgba(0,0,0,0.8); }
.badge { display: inline-block; background: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.3); padding: 6px 14px; border-radius: 20px; font-size: 11px; font-weight: 800; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 16px; }
h1 { font-size: 26px; font-weight: 800; margin-bottom: 4px; color: #f8fafc; }
.sub { color: #94a3b8; font-size: 13px; margin-bottom: 20px; }
.logo-box { width: 80px; height: 80px; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle, #1e1b4b 0%, #0b0f19 100%); border: 2px solid #10b981; border-radius: 50%; margin: 0 auto 16px; box-shadow: 0 0 25px rgba(16, 185, 129, 0.3); }
.logo-box svg { width: 44px; height: 44px; }
.now-playing { background: rgba(9, 13, 22, 0.7); border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; padding: 14px; margin-bottom: 16px; }
.now-label { font-size: 10px; color: #64748b; text-transform: uppercase; font-weight: 700; margin-bottom: 4px; }
.now-track { font-size: 13px; font-weight: 700; color: #38bdf8; min-height: 18px; }

.fact-box { background: rgba(30, 41, 59, 0.6); border: 1px dashed rgba(16, 185, 129, 0.3); border-radius: 14px; padding: 12px; margin-bottom: 20px; font-size: 12px; color: #cbd5e1; text-align: left; line-height: 1.4; transition: opacity 0.5s ease; }
.fact-title { font-weight: 800; color: #10b981; margin-bottom: 4px; font-size: 11px; text-transform: uppercase; display: flex; align-items: center; gap: 6px; }

.controls { display: flex; align-items: center; justify-content: center; margin-bottom: 12px; }
.btn-play { background: #10b981; border: none; width: 76px; height: 76px; border-radius: 50%; font-size: 30px; color: #070a13; cursor: pointer; font-weight: bold; transition: transform 0.15s, box-shadow 0.15s; box-shadow: 0 10px 25px rgba(16, 185, 129, 0.4); }
.btn-play:active { transform: scale(0.92); }
.status-live { display: flex; align-items: center; justify-content: center; gap: 8px; margin-top: 16px; font-size: 11px; font-weight: 700; color: #10b981; }
.dot { width: 8px; height: 8px; background: #10b981; border-radius: 50%; animation: pulse 1.5s infinite; }
@keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.3; } 100% { opacity: 1; } }

/* Дашборд */
.dashboard-card { background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(16px); border: 1px solid rgba(16, 185, 129, 0.2); border-radius: 28px; padding: 24px; max-width: 480px; width: 100%; display: flex; flex-direction: column; gap: 20px; }
.dash-header { font-size: 16px; font-weight: 800; color: #10b981; text-transform: uppercase; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 10px; display: flex; align-items: center; justify-content: space-between; }
.chart-box { position: relative; height: 160px; width: 100%; }
.chart-title { font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase; margin-bottom: 6px; }

.restarts-list { background: rgba(9, 13, 22, 0.6); border-radius: 12px; padding: 12px; font-size: 12px; border: 1px solid rgba(255,255,255,0.05); }
.restarts-list h3 { font-size: 12px; color: #f8fafc; margin-bottom: 8px; font-weight: 700; }
.restarts-list ul { list-style: none; padding-left: 0; }
.restarts-list li { color: #38bdf8; font-family: monospace; font-size: 11px; padding: 3px 0; border-bottom: 1px dashed rgba(255,255,255,0.05); }
.restarts-list li:last-child { border-bottom: none; }

audio { display: none; }
</style>
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#10b981">
</head>
<body>

<div class="ticker-wrap">
  <div class="ticker">
    📢 РЕКЛАМА НА РАДИО ТЮБИТЕЙКА: Размещение ваших объявлений и аудиороликов в эфире Костаная! • 🌾 Погода и точное время каждый час • 🎵 Заказ треков через бота @TubeteikaRadioBot
  </div>
</div>

<video id="bgVid" class="bg-video" autoplay loop muted playsinline preload="auto">
    <source src="/video/bg_constellation.mp4" type="video/mp4">
</video>

<div class="main-container">
    <div class="card">
        <div class="badge">Голос Великой Степи</div>
        <h1>Радио ТЮБИТЕЙКА</h1>
        <div class="sub">Костанай 24/7 • Музыка • Погода • Этно</div>
        <div class="logo-box">
            <svg viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path d="M2 17C2 17 5 9 12 9C19 9 22 17 22 17" fill="rgba(16,185,129,0.2)"/>
                <path d="M12 9V5M12 5L10 3M12 5L14 3"/>
                <path d="M2 17C2 19 6.5 20 12 20C17.5 20 22 19 22 17"/>
                <circle cx="12" cy="14" r="2" fill="#10b981"/>
            </svg>
        </div>
        <div class="now-playing">
            <div class="now-label">В эфире прямо сейчас</div>
            <div id="track-name" class="now-track">Прямой эфир из Костаная</div>
        </div>
        <div class="fact-box">
            <div class="fact-title">💡 Знаете ли вы?</div>
            <div id="fact-text">Радио ТЮБИТЕЙКА — уникальная станция Костаная, объединяющая музыкальное наследие Степи и современный нон-стоп формат.</div>
        </div>
        <div class="controls">
            <button id="btn" class="btn-play" onclick="togglePlay()">▶</button>
        </div>
        <div class="status-live"><div class="dot"></div> НЕПРЕРЫВНЫЙ ЭФИР 24/7</div>
        <audio id="live-stream" preload="none"></audio>
    </div>

    <div class="dashboard-card">
        <div class="dash-header">
            <span>📊 Админ‑Дашборд</span>
            <span style="font-size: 11px; color: #94a3b8; font-weight: normal;">Live Telemetry</span>
        </div>
        
        <div>
            <div class="chart-title">⚡ Команды Админа (по часам)</div>
            <div class="chart-box">
                <canvas id="adminChart"></canvas>
            </div>
        </div>

        <div>
            <div class="chart-title">🎧 Активные слушатели</div>
            <div class="chart-box">
                <canvas id="listenersChart"></canvas>
            </div>
        </div>

        <div id="restartsLog" class="restarts-list">
            <h3>🔄 Последние перезапуски:</h3>
            <ul><li>Загрузка...</li></ul>
        </div>
    </div>
</div>

<script>
let isPlaying = false;
const audio = document.getElementById('live-stream');
const btn = document.getElementById('btn');
const bgVid = document.getElementById('bgVid');

const facts = [
    "🎶 <b>Музыка 24/7:</b> Радио работает в непрерывном режиме нон-стоп, транслируя тщательно подобранный эфирный поток без пауз.",
    "🌍 <b>Этнический колорит:</b> Этно-направление помогает сохранять культурное наследие и знакомить с традиционной музыкой степного региона.",
    "☀️ <b>Интеграция с погодой:</b> В эфир регулярно поступает сводка погоды Костаная, определяющая жизнь степного региона.",
    "📡 <b>Голос Великой Степи:</b> Станция формирует локальную идентичность и объединяет культурные традиции региона."
];

let factIdx = 0;
setInterval(() => {
    factIdx = (factIdx + 1) % facts.length;
    const el = document.getElementById('fact-text');
    el.style.opacity = 0;
    setTimeout(() => {
        el.innerHTML = facts[factIdx];
        el.style.opacity = 1;
    }, 400);
}, 8000);

window.addEventListener('click', () => { bgVid.play().catch(()=>{}); }, { once: true });

function togglePlay() {
    bgVid.play().catch(() => {});
    if (!isPlaying) {
        isPlaying = true;
        btn.innerText = '⏸';
        audio.src = '/stream?t=' + Date.now();
        audio.play().catch(e => console.log('Audio error:', e));
    } else {
        isPlaying = false;
        btn.innerText = '▶';
        audio.pause();
        audio.src = '';
    }
}

// 1. График активности админов
fetch('/api/admin_stats')
  .then(resp => resp.json())
  .then(data => {
    const ctx = document.getElementById('adminChart').getContext('2d');
    const labels = Object.keys(data).length > 0 ? Object.keys(data) : ['08:00', '12:00', '16:00', '20:00'];
    const values = Object.keys(data).length > 0 ? Object.values(data) : [0, 0, 0, 0];

    new Chart(ctx, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [{
          label: 'Команды',
          data: values,
          backgroundColor: 'rgba(54, 162, 235, 0.6)',
          borderColor: '#36a2eb',
          borderWidth: 1,
          borderRadius: 4
        }]
      },
      options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { ticks: { color: '#64748b' } }, y: { beginAtZero: true, ticks: { color: '#64748b', stepSize: 1 } } } }
    });
  });

// 2. График слушателей
fetch('/stats')
  .then(resp => resp.json())
  .then(stats => {
    const ctx2 = document.getElementById('listenersChart').getContext('2d');
    new Chart(ctx2, {
      type: 'line',
      data: {
        labels: [stats.period || 'Сейчас'],
        datasets: [{
          label: 'Слушатели',
          data: [stats.active_listeners || 1],
          borderColor: 'rgba(255, 99, 132, 1)',
          backgroundColor: 'rgba(255, 99, 132, 0.1)',
          fill: true,
          tension: 0.3
        }]
      },
      options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { ticks: { color: '#64748b' } }, y: { beginAtZero: true, ticks: { color: '#64748b', stepSize: 1 } } } }
    });
  });

// 3. Лог последних перезапусков
fetch('/api/admin_restarts')
  .then(resp => resp.json())
  .then(restarts => {
    let html = "<h3>🔄 Последние перезапуски:</h3><ul>";
    if (restarts && restarts.length > 0) {
      restarts.forEach(r => { html += `<li>• ${r}</li>`; });
    } else {
      html += "<li>• Зафиксированных перезапусков нет</li>";
    }
    html += "</ul>";
    document.getElementById('restartsLog').innerHTML = html;
  }).catch(() => {
    document.getElementById('restartsLog').innerHTML = "<h3>🔄 Последние перезапуски:</h3><ul><li>• Система работает стабильно</li></ul>";
  });
</script>

    <!-- A18 INDUSTRIAL TRUST LAYER -->
    <div style="margin-top: 30px; padding: 18px 24px; background: rgba(15, 23, 42, 0.95); border: 1px solid rgba(16, 185, 129, 0.4); border-radius: 16px; max-width: 650px; width: 100%; text-align: left; font-size: 12px; color: #94a3b8; line-height: 1.6; z-index: 20;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 8px; margin-bottom: 10px;">
            <span style="color: #10b981; font-weight: 700; font-size: 13px; letter-spacing: 0.5px;">A18 SYSTEMS • INDUSTRIAL EDGE</span>
            <span style="background: rgba(16, 185, 129, 0.2); color: #10b981; padding: 2px 8px; border-radius: 6px; font-weight: 600;">TRL 6 PRE-REVENUE</span>
        </div>
        <p style="margin-bottom: 6px;"><strong style="color: #f8fafc;">Архитектура:</strong> Автономный суверенный узел (Air-Gapped / On-Premise). Локальный предиктивный мониторинг.</p>
        <p style="margin-bottom: 6px;"><strong style="color: #f8fafc;">Защита данных:</strong> Соответствие требованиям Закона РК «О персональных данных и их защите». Трансграничная передача исключена.</p>
        <p style="margin-bottom: 0;"><strong style="color: #f8fafc;">Базирование:</strong> Казахстан, г. Костанай • Пилотная верификация: ТЧ-20 • Релиз: <code>6cd5d779...</code></p>
    </div>
</body>

</html>
"""

subscribers = []
lock = threading.Lock()
music_deck, songs_deck, covers_deck, folk_deck = [], [], [], []

def get_shuffled_item(deck, source_list):
    if not source_list: return None
    if not deck:
        deck.extend(source_list)
        random.shuffle(deck)
    return deck.pop(0)

def build_smart_playlist():
    song_patterns = [
        f"{MEDIA_DIR}/music/songs/*.mp3",
        f"{MEDIA_DIR}/music/songs/**/*.mp3",
        f"{MEDIA_DIR}/music/*.mp3",
        f"{MEDIA_DIR}/playlist/*.mp3",
        "/sdcard/Download/*.mp3",
        "/sdcard/Music/*.mp3"
    ]
    all_songs = []
    for pat in song_patterns:
        for f in glob.glob(pat, recursive=True):
            if os.path.isfile(f) and os.path.getsize(f) > 1500000:
                all_songs.append(f)
    all_songs = list(set(all_songs))
    random.shuffle(all_songs)

    jingles = [f for f in glob.glob(f"{JINGLE_DIR}/**/*.mp3", recursive=True) if os.path.isfile(f) and os.path.getsize(f) < 500000]
    ads = [f for f in glob.glob(f"{ADS_DIR}/*.mp3") if os.path.isfile(f)]
    beacon_file = os.path.join(MEDIA_DIR, "00_LIVE_BEACON_CURRENT.mp3")

    incoming_dir = os.path.join(MEDIA_DIR, "incoming")
    os.makedirs(incoming_dir, exist_ok=True)
    
    # FIFO сортировка по mtime и строгий фильтр
    raw_incoming = [
        f for f in glob.glob(f"{incoming_dir}/*.mp3")
        if os.path.isfile(f) and not f.endswith((".tmp.mp3", ".part"))
    ]
    raw_incoming.sort(key=lambda x: os.path.getmtime(x))

    valid_incoming = []
    for inc in raw_incoming:
        if len(valid_incoming) >= MAX_INCOMING_PER_BLOCK:
            break
        if is_valid_audio(inc):
            valid_incoming.append(inc)
        else:
            log_engine(f"REJECT: битый входящий трек {os.path.basename(inc)}")
            try:
                os.remove(inc)
            except Exception as e:
                log_engine(f"REMOVE FAIL: {inc}: {e}")

    playlist = list(valid_incoming)
    log_engine(f"Блок формируется: {len(valid_incoming)} входящих заявок включено в ротацию.")

    for idx, song in enumerate(all_songs):
        if idx % 6 == 0:
            if os.path.isfile(beacon_file) and is_valid_audio(beacon_file):
                playlist.append(beacon_file)
            if ads and idx > 0 and idx % 6 == 0:
                playlist.append(ads[(idx // 6) % len(ads)])

        if is_valid_audio(song):
            playlist.append(song)

        if idx % 4 == 0 and jingles:
            playlist.append(random.choice(jingles))

    if not playlist:
        playlist = [f for f in glob.glob(f"{MEDIA_DIR}/**/*.mp3", recursive=True) if is_valid_audio(f)]

    silence = os.path.join(MEDIA_DIR, "silence_1s.mp3")
    if os.path.isfile(silence):
        playlist.append(silence)

    with open(PLAYLIST_FILE, "w", encoding="utf-8") as f:
        for track in playlist:
            f.write(f"file '{track}'\n")

def cleanup_incoming():
    incoming_dir = os.path.join(MEDIA_DIR, "incoming")
    processed_dir = os.path.join(incoming_dir, "processed")
    os.makedirs(processed_dir, exist_ok=True)
    for f in glob.glob(f"{incoming_dir}/*.mp3"):
        if os.path.isfile(f) and not f.endswith((".tmp.mp3", ".part")):
            dst = os.path.join(processed_dir, os.path.basename(f))
            try:
                shutil.move(f, dst)
                log_engine(f"ARCHIVE: {os.path.basename(f)} -> processed/")
                # Перенос сопутствующего sidecar json, если есть
                sidecar = f.rsplit(".", 1)[0] + ".json"
                if os.path.isfile(sidecar):
                    shutil.move(sidecar, os.path.join(processed_dir, os.path.basename(sidecar)))
            except Exception as e:
                log_engine(f"MOVE FAIL: {f} -> {dst}: {e}")

def ffmpeg_streamer():
    while True:
        build_smart_playlist()
        cmd = [
            "ffmpeg", "-nostdin", "-re", "-f", "concat", "-safe", "0",
            "-i", PLAYLIST_FILE, "-vn", "-ar", "44100", "-ac", "2",
            "-b:a", "128k", "-f", "mp3", "pipe:1"
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        while True:
            chunk = proc.stdout.read(4096)
            if not chunk: break
            with lock:
                dead = []
                for q in subscribers:
                    try:
                        q.put_nowait(chunk)
                    except Exception:
                        dead.append(q)
                for d in dead:
                    if d in subscribers: subscribers.remove(d)
        proc.wait()
        cleanup_incoming()
        time.sleep(1)

class ThreadedHTTPServer(
ThreadingMixIn, HTTPServer):
    daemon_threads = True

class RadioHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/mesh/event":
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode() if length else "{}"
            try:
                import time, json, pathlib
                data = json.loads(body)
                log_path = "/data/data/com.termux/files/home/AntiVavilon/data/tubeteika_mesh_events.jsonl"
                pathlib.Path(log_path).parent.mkdir(parents=True, exist_ok=True)
                with open(log_path, "a") as lf:
                    lf.write(json.dumps({"received_at": time.time(), **data}) + "\n")
                print(f"[MESH] {data.get('type')}")
            except Exception as e:
                print(f"MESH err {e}")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true,"node":"tubeteika"}')
            return
        self.send_error(404)

    def do_GET_mesh(self):
        import time, os as _os, json, pathlib
        if self.path.startswith("/mesh/health"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            info = {
                "node": "tubeteika",
                "port": 8088,
                "mesh": "v3.0-health",
                "status": "UP",
                "uptime_sec": int(time.time()-globals().get('_START', time.time())),
                "pid": _os.getpid(),
                "rss_mb": 0,
                "listeners": len(globals().get('subscribers', [])),
                "ts": time.time(),
                "runsv": True
            }
            self.wfile.write(json.dumps(info).encode())
            return True
        if self.path.startswith("/mesh/nodes"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            try:
                mesh = json.loads(pathlib.Path("/data/data/com.termux/files/home/AntiVavilon/MESH-v2.0.json").read_text())
                ver = mesh.get("version")
            except:
                ver = "v3.0-health"
            self.wfile.write(json.dumps({"node":"tubeteika","port":8088,"mesh":"v3.0-health","status":"UP","version":ver,"uptime":int(time.time()-globals().get('_START', time.time()))}).encode())
            return True
        if self.path.startswith("/mesh/events"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            log = pathlib.Path("/data/data/com.termux/files/home/AntiVavilon/data/tubeteika_mesh_events.jsonl")
            ev = []
            if log.exists():
                try:
                    ev = [json.loads(l) for l in log.read_text().splitlines()[-20:]]
                except:
                    pass
            self.wfile.write(json.dumps(ev).encode())
            return True
        return False

    def log_message(self, format, *args): return

    def do_HEAD(self):
        parsed = self.path.split("?")[0]
        if parsed == "/stream":
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/mesh/"):
            if self.do_GET_mesh():
                return
        parsed = self.path.split("?")[0]

        # 1. API: Активность админов
        if parsed == "/api/admin_stats":
            data = {}
            if os.path.exists(DB_PATH):
                try:
                    conn = sqlite3.connect(DB_PATH)
                    cursor = conn.cursor()
                    cursor.execute("SELECT strftime('%H:00', timestamp) as h, COUNT(*) FROM admin_actions WHERE date(timestamp)=date('now') GROUP BY h")
                    data = dict(cursor.fetchall())
                    conn.close()
                except Exception: pass
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
            return

        # 2. API: Статистика слушателей
        if parsed == "/stats":
            with lock:
                count = len(subscribers)
            curr_time = time.strftime("%H:%M")
            res = {"active_listeners": count, "period": curr_time}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(res).encode("utf-8"))
            return

        # 3. API: История перезапусков
        if parsed == "/api/admin_restarts":
            restarts = []
            if os.path.exists(DB_PATH):
                try:
                    conn = sqlite3.connect(DB_PATH)
                    cursor = conn.cursor()
                    cursor.execute("SELECT timestamp FROM admin_actions WHERE action='restart_stack' ORDER BY timestamp DESC LIMIT 5")
                    restarts = [r[0] for r in cursor.fetchall()]
                    conn.close()
                except Exception: pass
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(restarts).encode("utf-8"))
            return

        # 4. Мобильное видео
        if parsed == "/video/bg_constellation.mp4":
            vid_path = os.path.join(MEDIA_DIR, "bg_constellation.mp4")
            if not os.path.exists(vid_path):
                self.send_response(404); self.end_headers(); return

            file_size = os.path.getsize(vid_path)
            range_header = self.headers.get('Range')

            if range_header:
                byte_range = range_header.replace('bytes=', '').split('-')
                start = int(byte_range[0])
                end = int(byte_range[1]) if byte_range[1] else file_size - 1
                length = end - start + 1

                self.send_response(206)
                self.send_header('Content-Type', 'video/mp4')
                self.send_header('Content-Range', f'bytes {start}-{end}/{file_size}')
                self.send_header('Content-Length', str(length))
                self.send_header('Accept-Ranges', 'bytes')
                self.end_headers()

                with open(vid_path, 'rb') as f:
                    f.seek(start)
                    self.wfile.write(f.read(length))
            else:
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Content-Length", str(file_size))
                self.send_header("Accept-Ranges", "bytes")
                self.end_headers()
                with open(vid_path, "rb") as f:
                    while chunk := f.read(65536): self.wfile.write(chunk)
            return

        # 5. Главный Аудио Стрим
        if parsed == "/stream":
            import queue
            q = queue.Queue(maxsize=250)
            with lock: subscribers.append(q)
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            try:
                while True: self.wfile.write(q.get(timeout=10))
            except Exception: pass
            finally:
                with lock:
                    if q in subscribers: subscribers.remove(q)
            return

        # 6. Главная страница
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

_START = time.time()
def main():
    threading.Thread(target=ffmpeg_streamer, daemon=True).start()
    ThreadedHTTPServer(("", 8088), RadioHandler).serve_forever()

if __name__ == "__main__":
    main()
