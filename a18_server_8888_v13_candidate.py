import os
import glob
import json
import mimetypes
import time
import hashlib
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler

BASE_DIR = os.path.expanduser("~/AntiVavilon")

START_MONOTONIC = time.monotonic()
CANDIDATE_PORT = 8890

class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True

HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Радио-102 • Прямой Эфир 24/7</title>
    <style>
        body { font-family: -apple-system, sans-serif; background: #0a0b12; color: #fff; text-align: center; padding: 15px; margin: 0; }
        .card { background: #161827; border: 1px solid #292d45; border-radius: 18px; padding: 20px; max-width: 460px; margin: auto; box-shadow: 0 10px 30px rgba(0,0,0,0.8); }
        .live { display: inline-block; background: #e53935; color: #fff; padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: bold; }
        .title { font-size: 26px; font-weight: 900; color: #42a5f5; margin: 8px 0 2px; }
        .sub { font-size: 12px; color: #90caf9; margin-bottom: 15px; }
        .now-box { background: #20243b; border-radius: 12px; padding: 12px; margin-bottom: 12px; text-align: left; border-left: 4px solid #00e676; }
        .now-title { font-size: 14px; font-weight: bold; color: #80d8ff; }
        audio { width: 100%; height: 45px; margin-top: 8px; outline: none; }
        .controls { display: flex; justify-content: center; gap: 10px; margin: 10px 0; }
        button { background: #1e88e5; color: #fff; border: none; padding: 8px 16px; border-radius: 8px; font-weight: bold; cursor: pointer; font-size: 14px; }
        .grid-box { text-align: left; background: #10121e; border-radius: 10px; padding: 10px; max-height: 280px; overflow-y: auto; margin-top: 15px; }
        .grid-item { padding: 8px; border-bottom: 1px solid #1c1f30; font-size: 13px; color: #b0bec5; cursor: pointer; display: flex; justify-content: space-between; }
        .grid-item.active { color: #00e676; font-weight: bold; background: #1b2238; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="card">
        <div class="live">● ПРЯМОЙ ЭФИР 24/7</div>
        <div class="title">🎙 РАДИО-102</div>
        <div class="sub">Костанайский цифровой вещательный узел</div>

        <div class="now-box">
            <div style="font-size:11px; color:#90a4ae;">СЕЙЧАС В ЭФИРЕ:</div>
            <div id="trackTitle" class="now-title">Загрузка эфира...</div>
            <audio id="audio" controls autoplay></audio>
        </div>

        <div class="controls">
            <button onclick="prev()">⏮ Назад</button>
            <button onclick="next()">Вперёд ⏭</button>
        </div>

        <div style="text-align:left; font-size:12px; color:#90a4ae; font-weight:bold; margin-top:12px;">
            ПРОГРАММНАЯ СЕТКА ЭФИРА (Кликните для переключения):
        </div>
        <div id="gridList" class="grid-box"></div>
    </div>

    <script>
        let playlist = [];
        let cur = 0;
        const audio = document.getElementById('audio');
        const titleEl = document.getElementById('trackTitle');
        const listEl = document.getElementById('gridList');

        fetch('/api/grid').then(r => r.json()).then(d => {
            playlist = d.tracks;
            render();
            if (playlist.length > 0) play(0);
        });

        function render() {
            listEl.innerHTML = '';
            playlist.forEach((t, i) => {
                const row = document.createElement('div');
                row.className = 'grid-item' + (i === cur ? ' active' : '');
                const cleanName = decodeURIComponent(t.replace('.mp3','').replace(/_/g, ' '));
                row.innerHTML = `<span>${i+1}. ${cleanName}</span><span>▶</span>`;
                row.onclick = () => play(i);
                listEl.appendChild(row);
            });
        }

        function play(i) {
            if (!playlist.length) return;
            cur = (i + playlist.length) % playlist.length;
            audio.src = '/media/radio/' + encodeURIComponent(playlist[cur]);
            const name = decodeURIComponent(playlist[cur].replace('.mp3','').replace(/_/g, ' '));
            titleEl.innerText = (cur + 1) + '. ' + name;
            render();
            audio.play().catch(e => {});
        }

        function next() { play(cur + 1); }
        function prev() { play(cur - 1); }

        // Бесшовный переход к следующей передаче в эфирной сетке
        audio.addEventListener('ended', next);
    </script>
</body>
</html>
"""

class GridHandler(BaseHTTPRequestHandler):
    server_version = "A18-RADIO"
    sys_version = ""

    def _build_grid(self):
        files = sorted(
            glob.glob(os.path.join(BASE_DIR, "media/radio/*.mp3"))
        )

        names = [
            os.path.basename(f)
            for f in files
            if os.path.basename(f) != "radio102_live_broadcast.mp3"
        ]

        return {"tracks": names}

    def _serve_request(self, head_only=False):
        if self.path == '/api/grid':
            files = sorted(glob.glob(os.path.join(BASE_DIR, "media/radio/*.mp3")))
            names = [os.path.basename(f) for f in files if os.path.basename(f) != 'radio102_live_broadcast.mp3']
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            if not head_only:
                self.wfile.write(json.dumps({"tracks": names}).encode('utf-8'))
            return

        if self.path in ['/', '/index.html']:
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Cache-Control', 'no-cache, no-store')
            self.end_headers()
            if not head_only:
                self.wfile.write(HTML.encode('utf-8'))
            return

        from urllib.parse import unquote
        from pathlib import Path

        raw_path = self.path.split('?', 1)[0]

        try:
            decoded_path = unquote(raw_path)

            # HTTP allowlist:
            # only /media/radio/<filename>.mp3 is publicly readable.
            prefix = "/media/radio/"
            if not decoded_path.startswith(prefix):
                self.send_error(404)
                return

            relative_name = decoded_path[len(prefix):]

            # No nested paths, directories, or non-MP3 files.
            if (
                not relative_name
                or "/" in relative_name
                or "\\" in relative_name
                or not relative_name.lower().endswith(".mp3")
            ):
                self.send_error(404)
                return

            radio_root = (Path(BASE_DIR) / "media" / "radio").resolve()
            requested = (radio_root / relative_name).resolve()

            # Security boundary:
            # requested path MUST remain inside media/radio.
            requested.relative_to(radio_root)

        except (ValueError, OSError):
            self.send_error(404)
            return

        file_path = str(requested)

        if os.path.exists(file_path) and os.path.isfile(file_path):
            file_size = os.path.getsize(file_path)
            range_header = self.headers.get('Range')

            start = 0
            end = file_size - 1
            status = 200

            if range_header and range_header.startswith('bytes='):
                try:
                    spec = range_header[6:].split(',', 1)[0].strip()

                    if '-' not in spec:
                        raise ValueError("invalid range")

                    start_s, end_s = spec.split('-', 1)

                    if start_s == '':
                        suffix = int(end_s)
                        if suffix <= 0:
                            raise ValueError("invalid suffix")
                        start = max(0, file_size - suffix)
                    else:
                        start = int(start_s)
                        if start < 0 or start >= file_size:
                            raise ValueError("range start outside file")

                        if end_s:
                            end = int(end_s)
                        else:
                            end = file_size - 1

                        end = min(end, file_size - 1)

                    if start > end:
                        raise ValueError("invalid range")

                    status = 206

                except (ValueError, TypeError):
                    self.send_response(416)
                    self.send_header(
                        'Content-Range',
                        f'bytes */{file_size}'
                    )
                    self.end_headers()
                    return

            content_length = end - start + 1

            self.send_response(status)
            self.send_header(
                'Content-Type',
                'audio/mpeg'
            )
            self.send_header(
                'X-Content-Type-Options',
                'nosniff'
            )
            self.send_header(
                'Cache-Control',
                'no-store'
            )
            self.send_header('Content-Length', str(content_length))
            self.send_header('Accept-Ranges', 'bytes')

            if status == 206:
                self.send_header(
                    'Content-Range',
                    f'bytes {start}-{end}/{file_size}'
                )

            self.end_headers()

            if head_only:
                return

            with open(file_path, 'rb') as f:
                f.seek(start)
                remaining = content_length

                while remaining > 0:
                    chunk = f.read(min(65536, remaining))
                    if not chunk:
                        break

                    self.wfile.write(chunk)
                    remaining -= len(chunk)

        else:
            self.send_error(404)

    def do_GET(self):
        path = self.path.split("?", 1)[0]

        if path == "/health":
            body = b'{"service":"A18-RADIO","version":"1.3","status":"ok"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/status":
            from pathlib import Path

            project_root = Path(BASE_DIR)
            radio_dir = project_root / "media" / "radio"
            audio_files = sorted(radio_dir.glob("*.mp3")) if radio_dir.exists() else []

            grid_response = None
            try:
                grid_response = self._build_grid()
            except Exception:
                grid_response = None

            if isinstance(grid_response, dict):
                raw_tracks = grid_response.get("tracks", [])
            else:
                raw_tracks = []

            grid_files = {
                str(x)
                for x in raw_tracks
                if isinstance(x, str)
            }

            filesystem_files = {
                p.name
                for p in audio_files
                if p.name != "radio102_live_broadcast.mp3"
            }

            missing_files = sorted(grid_files - filesystem_files)
            extra_files = sorted(filesystem_files - grid_files)

            grid_count = len(grid_files)
            filesystem_count = len(filesystem_files)

            status = "ok" if not missing_files and not extra_files else "degraded"

            grid_payload = json.dumps(
                sorted(grid_files),
                ensure_ascii=False,
                separators=(",", ":")
            ).encode("utf-8")

            grid_sha256 = hashlib.sha256(grid_payload).hexdigest()

            try:
                with open(__file__, "rb") as source_file:
                    source_sha256 = hashlib.sha256(
                        source_file.read()
                    ).hexdigest()
            except Exception:
                source_sha256 = None

            body = json.dumps({
                "service": "A18-RADIO",
                "version": "1.3",
                "status": status,
                "tracks": grid_count,
                "audio_files": filesystem_count,
                "grid_missing": len(missing_files),
                "filesystem_extra": len(extra_files),
                "release": "A18_RADIO_v1.3",
                "port": CANDIDATE_PORT,
                "pid": os.getpid(),
                "uptime_seconds": round(
                    time.monotonic() - START_MONOTONIC,
                    3
                ),
                "server_time_utc": datetime.now(
                    timezone.utc
                ).isoformat(),
                "grid_sha256": grid_sha256,
                "source_sha256": source_sha256
            }, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "application/json; charset=utf-8"
            )
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Length",
                str(len(body))
            )
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/build":
            try:
                with open(__file__, "rb") as source_file:
                    source_sha256 = hashlib.sha256(
                        source_file.read()
                    ).hexdigest()
            except Exception:
                source_sha256 = None

            body = json.dumps({
                "service": "A18-RADIO",
                "release": "A18_RADIO_v1.3",
                "version": "1.3",
                "candidate": True,
                "port": CANDIDATE_PORT,
                "source": os.path.basename(__file__),
                "source_sha256": source_sha256
            }, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "application/json; charset=utf-8"
            )
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Length",
                str(len(body))
            )
            self.end_headers()
            self.wfile.write(body)
            return

        self._serve_request(head_only=False)

    def do_HEAD(self):
        self._serve_request(head_only=True)

    def _method_not_allowed(self):
        self.send_response(405)
        self.send_header('Allow', 'GET, HEAD')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_POST(self):
        self._method_not_allowed()

    def do_PUT(self):
        self._method_not_allowed()

    def do_DELETE(self):
        self._method_not_allowed()

    def do_PATCH(self):
        self._method_not_allowed()

    def do_OPTIONS(self):
        self._method_not_allowed()

    def log_message(self, *args):
        pass

def run():
    server = ReusableHTTPServer(("0.0.0.0", CANDIDATE_PORT), GridHandler)
    server.serve_forever()

if __name__ == "__main__":
    run()
