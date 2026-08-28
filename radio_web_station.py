import os
import json
import socket
import urllib.request
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = 8888
MEDIA_DIR = os.path.expanduser("~/AntiVavilon/media/radio")

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Radio 102 — NextGen Web Player</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { 
            background: #0d0f12; 
            color: #e0e6ed; 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .player-card {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 16px;
            width: 100%;
            max-width: 480px;
            padding: 24px;
            box-shadow: 0 12px 32px rgba(0,0,0,0.5);
            position: relative;
            overflow: hidden;
        }
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        .badge {
            background: rgba(0, 255, 102, 0.1);
            color: #00ff66;
            border: 1px solid rgba(0, 255, 102, 0.3);
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 1px;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .dot { width: 8px; height: 8px; background: #00ff66; border-radius: 50%; box-shadow: 0 0 8px #00ff66; animation: pulse 1.5s infinite; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
        
        .geo-tag { font-size: 0.8rem; color: #8b949e; }
        
        .visualizer-container {
            width: 100%;
            height: 90px;
            background: #0d1117;
            border-radius: 12px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            border: 1px solid #21262d;
        }
        canvas { width: 100%; height: 100%; border-radius: 12px; }

        .track-info { margin-bottom: 20px; text-align: center; }
        .track-title { font-size: 1.1rem; font-weight: 600; color: #f0f6fc; margin-bottom: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .station-name { font-size: 0.85rem; color: #58a6ff; font-weight: 500; }

        audio { width: 100%; margin-bottom: 20px; outline: none; filter: invert(0.9) hue-rotate(180deg); }

        .controls { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 20px; }
        .btn {
            background: #21262d;
            color: #c9d1d9;
            border: 1px solid #30363d;
            padding: 10px;
            border-radius: 8px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
        }
        .btn:hover { background: #30363d; color: #fff; }
        .btn.active { background: rgba(88, 166, 255, 0.15); color: #58a6ff; border-color: #58a6ff; }

        .playlist-title { font-size: 0.85rem; color: #8b949e; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px; }
        .playlist-box {
            list-style: none;
            max-height: 220px;
            overflow-y: auto;
            border: 1px solid #21262d;
            border-radius: 8px;
            background: #0d1117;
        }
        .playlist-box li {
            padding: 10px 14px;
            font-size: 0.9rem;
            border-bottom: 1px solid #161b22;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: #8b949e;
            transition: background 0.15s;
        }
        .playlist-box li:hover { background: #161b22; color: #c9d1d9; }
        .playlist-box li.playing { background: rgba(0, 255, 102, 0.08); color: #00ff66; font-weight: 600; }
    </style>
</head>
<body>

<div class="player-card">
    <div class="header">
        <div class="badge"><div class="dot"></div> LIVE AIR</div>
        <div class="geo-tag" id="geo-info">Локация: Определение...</div>
    </div>

    <div class="visualizer-container">
        <canvas id="visualizer"></canvas>
    </div>

    <div class="track-info">
        <div class="track-title" id="current-track">Загрузка эфира...</div>
        <div class="station-name">AntiVavilon Radio • 102.0 FM</div>
    </div>

    <audio id="audio" controls crossorigin="anonymous"></audio>

    <div class="controls">
        <button class="btn" id="btn-shuffle" onclick="toggleShuffle()">🔀 Shuffle</button>
        <button class="btn" id="btn-repeat" onclick="toggleRepeat()">🔁 Repeat</button>
    </div>

    <div class="playlist-title">Сетка вещания</div>
    <ul class="playlist-box" id="playlist"></ul>
</div>

<script>
    const audio = document.getElementById("audio");
    const playlistEl = document.getElementById("playlist");
    const trackTitle = document.getElementById("current-track");
    const geoEl = document.getElementById("geo-info");
    const canvas = document.getElementById("visualizer");
    const ctx = canvas.getContext("2d");

    let tracks = [];
    let currentIndex = 0;
    let isShuffle = false;
    let isRepeat = false;
    let audioCtx, analyser, source, dataArray;

    audio.volume = localStorage.getItem("radio_vol") || 0.8;

    function initAudioContext() {
        if (!audioCtx) {
            audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            analyser = audioCtx.createAnalyser();
            source = audioCtx.createMediaElementSource(audio);
            source.connect(analyser);
            analyser.connect(audioCtx.destination);
            analyser.fftSize = 64;
            dataArray = new Uint8Array(analyser.frequencyBinCount);
            drawVisualizer();
        }
    }

    function drawVisualizer() {
        requestAnimationFrame(drawVisualizer);
        if (!analyser) return;

        analyser.getByteFrequencyData(dataArray);
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        const barWidth = (canvas.width / dataArray.length) * 2;
        let x = 0;

        for (let i = 0; i < dataArray.length; i++) {
            const barHeight = (dataArray[i] / 255) * canvas.height;
            ctx.fillStyle = `rgb(0, ${Math.min(255, barHeight * 3 + 100)}, 102)`;
            ctx.fillRect(x, canvas.height - barHeight, barWidth - 2, barHeight);
            x += barWidth;
        }
    }

    async function loadPlaylist() {
        try {
            const res = await fetch("/api/playlist");
            const data = await res.json();
            tracks = data.tracks || [];
            if (data.listener_geo) {
                geoEl.innerText = `${data.listener_geo.city}, ${data.listener_geo.country}`;
            }
            renderPlaylist();

            const lastTrack = localStorage.getItem("radio_last_track");
            if (lastTrack) {
                const idx = tracks.findIndex(t => t.url === lastTrack);
                if (idx !== -1) currentIndex = idx;
            }
            if (tracks.length > 0) playTrack(currentIndex, false);
        } catch (e) {
            trackTitle.innerText = "Ошибка подключение к эфиру";
        }
    }

    function renderPlaylist() {
        playlistEl.innerHTML = "";
        tracks.forEach((t, i) => {
            const li = document.createElement("li");
            li.innerText = t.title;
            if (i === currentIndex) li.classList.add("playing");
            li.onclick = () => playTrack(i);
            playlistEl.appendChild(li);
        });
    }

    function updateMediaSession(track) {
        if ('mediaSession' in navigator) {
            navigator.mediaSession.metadata = new MediaMetadata({
                title: track.title,
                artist: "Radio 102 — AntiVavilon",
                album: "Live Broadcast",
                artwork: [
                    { src: 'https://cdn-icons-png.flaticon.com/512/3659/3659738.png', sizes: '512x512', type: 'image/png' }
                ]
            });

            navigator.mediaSession.setActionHandler('play', () => audio.play());
            navigator.mediaSession.setActionHandler('pause', () => audio.pause());
            navigator.mediaSession.setActionHandler('previoustrack', () => playTrack((currentIndex - 1 + tracks.length) % tracks.length));
            navigator.mediaSession.setActionHandler('nexttrack', () => playTrack((currentIndex + 1) % tracks.length));
        }
    }

    function playTrack(index, autoplay = true) {
        currentIndex = index;
        const track = tracks[currentIndex];
        audio.src = track.url;
        trackTitle.innerText = track.title;
        localStorage.setItem("radio_last_track", track.url);
        renderPlaylist();
        updateMediaSession(track);

        if (autoplay) {
            initAudioContext();
            audio.play();
        }
    }

    audio.onplay = () => initAudioContext();

    audio.onended = () => {
        if (isRepeat) {
            audio.play();
        } else if (isShuffle) {
            playTrack(Math.floor(Math.random() * tracks.length));
        } else {
            playTrack((currentIndex + 1) % tracks.length);
        }
    };

    audio.onvolumechange = () => localStorage.setItem("radio_vol", audio.volume);

    function toggleShuffle() {
        isShuffle = !isShuffle;
        document.getElementById("btn-shuffle").classList.toggle("active", isShuffle);
    }

    function toggleRepeat() {
        isRepeat = !isRepeat;
        document.getElementById("btn-repeat").classList.toggle("active", isRepeat);
    }

    loadPlaylist();
</script>
</body>
</html>
"""

class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True

def get_geo_info(ip):
    if ip in ["127.0.0.1", "localhost", "::1"]:
        return {"city": "Костанай", "country": "Казахстан"}
    try:
        url = f"http://ip-api.com/json/{ip}?lang=ru"
        req = urllib.request.urlopen(url, timeout=2)
        data = json.loads(req.read().decode())
        if data.get("status") == "success":
            return {"city": data.get("city", "Костанай"), "country": data.get("country", "Казахстан")}
    except Exception:
        pass
    return {"city": "Костанай", "country": "Казахстан"}

class RadioHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

    def do_GET(self):
        try:
            client_ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
            geo = get_geo_info(client_ip)

            if self.path == "/":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
            elif self.path == "/api/playlist":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                
                tracks = []
                if os.path.exists(MEDIA_DIR):
                    for root, _, files in os.walk(MEDIA_DIR):
                        for file in sorted(files):
                            if file.endswith(".mp3"):
                                rel_path = os.path.relpath(os.path.join(root, file), MEDIA_DIR)
                                tracks.append({
                                    "title": file,
                                    "url": f"/media/{rel_path}"
                                })
                response_data = {
                    "listener_geo": geo,
                    "tracks": tracks
                }
                self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode("utf-8"))
            elif self.path.startswith("/media/"):
                rel_path = self.path.replace("/media/", "")
                file_path = os.path.join(MEDIA_DIR, rel_path)
                if os.path.exists(file_path):
                    self.send_response(200)
                    self.send_header("Content-Type", "audio/mpeg")
                    self.send_header("Content-Length", str(os.path.getsize(file_path)))
                    self.end_headers()
                    with open(file_path, "rb") as f:
                        while chunk := f.read(65536):
                            self.wfile.write(chunk)
                else:
                    self.send_error(404, "File Not Found")
            else:
                self.send_error(404)
        except (BrokenPipeError, ConnectionResetError):
            pass

if __name__ == "__main__":
    server = ReusableHTTPServer(("0.0.0.0", PORT), RadioHandler)
    print(f"[✓] Обновленный веб-плеер запущен на http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
