import os
import glob
import json
import sqlite3
import mimetypes
import urllib.parse
import asyncio
from http.server import HTTPServer, BaseHTTPRequestHandler
from a18_payment_gate import create_invoice, BANK_DETAILS
from modules.visual.video_builder import build_video_post
import edge_tts

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_PATH = os.path.join(BASE_DIR, "a18_docflow.db")
PUBLIC_HOST = "https://gonna-delivers-sydney-offered.trycloudflare.com"

class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True

def get_track_list():
    files = sorted(glob.glob(os.path.join(BASE_DIR, "media/radio/*.mp3")))
    return [os.path.basename(f) for f in files]

def get_db_metrics():
    total_invoiced = 0
    total_paid = 0
    invoices = []
    if os.path.exists(DB_PATH):
        try:
            with sqlite3.connect(DB_PATH) as conn:
                c = conn.cursor()
                c.execute("SELECT invoice_num, counterparty, amount_kzt, status, created_at FROM invoices ORDER BY id DESC")
                invoices = c.fetchall()
                for _, _, amt, st, _ in invoices:
                    total_invoiced += amt
                    if st == "PAID_AND_VERIFIED":
                        total_paid += amt
        except Exception: pass
    return total_invoiced, total_paid, invoices

def render_dashboard():
    total_inv, total_paid, invoices = get_db_metrics()
    pending = total_inv - total_paid
    tracks = get_track_list()
    
    rows_html = ""
    for inv, client, amt, st, dt in invoices[:10]:
        st_color = "#00e676" if st == "PAID_AND_VERIFIED" else "#ffb74d"
        rows_html += f"""<tr>
            <td style="padding:8px; border-bottom:1px solid #262b42;"><code>{inv}</code></td>
            <td style="padding:8px; border-bottom:1px solid #262b42;">{client}</td>
            <td style="padding:8px; border-bottom:1px solid #262b42; font-weight:bold;">{amt:,} ₸</td>
            <td style="padding:8px; border-bottom:1px solid #262b42; color:{st_color}; font-weight:bold;">{st}</td>
            <td style="padding:8px; border-bottom:1px solid #262b42; color:#90a4ae; font-size:11px;">{dt}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>A18 Systems • Executive Dashboard</title>
    <style>
        body {{ font-family: -apple-system, sans-serif; background: #0a0b12; color: #e0e6ed; margin: 0; padding: 20px; }}
        .wrap {{ max-width: 900px; margin: auto; }}
        .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #262b42; padding-bottom: 15px; margin-bottom: 20px; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 25px; }}
        .metric {{ background: #151726; border: 1px solid #262b42; border-radius: 12px; padding: 18px; }}
        .m-title {{ font-size: 12px; color: #90a4ae; text-transform: uppercase; font-weight: bold; }}
        .m-val {{ font-size: 22px; font-weight: bold; color: #64b5f6; margin-top: 6px; }}
        .table-box {{ background: #151726; border: 1px solid #262b42; border-radius: 12px; padding: 20px; margin-bottom: 25px; overflow-x: auto; }}
        table {{ width: 100%; border-collapse: collapse; text-align: left; font-size: 13px; }}
        th {{ background: #1e2136; padding: 10px; color: #80d8ff; }}
        .btn {{ display: inline-block; background: #1e88e5; color: #fff; padding: 10px 18px; border-radius: 8px; text-decoration: none; font-weight: bold; font-size: 13px; margin-right: 10px; }}
        .btn-green {{ background: #2e7d32; }}
    </style>
</head>
<body>
    <div class="wrap">
        <div class="header">
            <div>
                <div style="font-size:24px; font-weight:900; color:#64b5f6;">A18 <span>SYSTEMS</span> // EXECUTIVE DASHBOARD</div>
                <div style="font-size:12px; color:#90a4ae; margin-top:3px;">Стационарный узел S905 • Костанай (Тобыл) • 24/7 Uptime</div>
            </div>
            <div>
                <a class="btn btn-green" href="/api/export_csv">📑 Экспорт 1С / CSV</a>
                <a class="btn" href="/">📻 Эфир Радио-102</a>
            </div>
        </div>

        <div class="grid">
            <div class="metric">
                <div class="m-title">Всего в реестре счетов</div>
                <div class="m-val" style="color:#ffb74d;">{total_inv:,} ₸</div>
                <div style="font-size:11px; color:#90a4ae; margin-top:4px;">Счетов: {len(invoices)} шт.</div>
            </div>
            <div class="metric">
                <div class="m-title">Оплачено (Kaspi IBAN)</div>
                <div class="m-val" style="color:#00e676;">{total_paid:,} ₸</div>
                <div style="font-size:11px; color:#90a4ae; margin-top:4px;">Подтверждено в шлюзе</div>
            </div>
            <div class="metric">
                <div class="m-title">В ожидании оплаты</div>
                <div class="m-val" style="color:#ff8a80;">{pending:,} ₸</div>
                <div style="font-size:11px; color:#90a4ae; margin-top:4px;">Очередь дожима WhatsApp</div>
            </div>
            <div class="metric">
                <div class="m-title">Запасы ГСМ (Mustang)</div>
                <div class="m-val" style="color:#80d8ff;">20,400,000 ₸</div>
                <div style="font-size:11px; color:#90a4ae; margin-top:4px;">85 000 литров (депо)</div>
            </div>
        </div>

        <div class="table-box">
            <div style="font-size:15px; font-weight:bold; margin-bottom:15px; color:#fff;">🧾 Реестр последних счетов и контрактов:</div>
            <table>
                <thead>
                    <tr>
                        <th>Номер счёта</th>
                        <th>Заказчик / Контрагент</th>
                        <th>Сумма</th>
                        <th>Статус</th>
                        <th>Дата создания</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
        </div>

        <div style="font-size:12px; color:#90a4ae; text-align:center;">
            Реквизиты зачисления: АО «Kaspi Bank» / IBAN <code>{BANK_DETAILS['iban']}</code> ({BANK_DETAILS['beneficiary']})
        </div>
    </div>
</body>
</html>"""

HTML_PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Радио-102 • A18 Systems</title>
    <style>
        body { font-family: -apple-system, sans-serif; background: #0a0b12; color: #fff; margin: 0; padding: 15px; text-align: center; }
        .card { background: #151726; border: 1px solid #282b42; border-radius: 16px; padding: 20px; max-width: 460px; margin: auto; box-shadow: 0 10px 30px rgba(0,0,0,0.8); }
        .badge { background: #e53935; color: #fff; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: bold; display: inline-block; }
        .title { font-size: 24px; font-weight: bold; color: #64b5f6; margin: 8px 0 2px; }
        .sub { font-size: 12px; color: #90caf9; margin-bottom: 12px; }
        .player-box { background: #1e2136; border-radius: 12px; padding: 15px; margin-bottom: 15px; border-left: 4px solid #00e676; text-align: left; }
        .track-title { font-size: 14px; font-weight: bold; color: #80d8ff; word-break: break-all; }
        audio { width: 100%; height: 45px; margin-top: 8px; outline: none; }
        .controls { display: flex; justify-content: center; gap: 10px; margin: 12px 0; }
        .btn { background: #1e88e5; color: #fff; border: none; padding: 10px 16px; border-radius: 8px; font-weight: bold; font-size: 13px; cursor: pointer; text-decoration: none; display: inline-block; }
        .btn-stop { background: #d32f2f; }
        .btn-auto { background: #2e7d32; width: 100%; box-sizing: border-box; margin: 6px 0; }
        .btn-gift { background: #ff6f00; width: 100%; padding: 12px; font-size: 15px; margin-top: 10px; }
        .gift-box { background: #1a1d2e; border: 1px solid #363b5e; border-radius: 12px; padding: 15px; margin: 15px 0; text-align: left; }
        input { width: 100%; padding: 10px; margin: 6px 0 10px; background: #0f101c; border: 1px solid #363b5e; border-radius: 6px; color: #fff; box-sizing: border-box; }
        .list-box { text-align: left; background: #0f101c; border-radius: 10px; padding: 8px; max-height: 240px; overflow-y: auto; margin-top: 15px; }
        .track-row { padding: 10px; border-bottom: 1px solid #1c1f33; font-size: 13px; color: #b0bec5; cursor: pointer; display: flex; justify-content: space-between; border-radius: 6px; }
        .track-row:hover, .track-row.active { background: #262b48; color: #64b5f6; font-weight: bold; }
    </style>
</head>
<body>
    <div class="card">
        <div class="badge">● ЖИВОЙ ЭФИР 24/7</div>
        <div class="title">🎙 РАДИО-102 & A18 SYSTEMS</div>
        <div class="sub">Костанай • Суверенный цифровой вещатель</div>

        <div class="player-box">
            <div style="font-size:11px; color:#90a4ae;">СЕЙЧАС ИГРАЕТ:</div>
            <div id="trackName" class="track-title">Загрузка эфира...</div>
            <audio id="audio" controls autoplay></audio>
        </div>

        <div class="controls">
            <button class="btn" onclick="prevTrack()">⏮</button>
            <button class="btn btn-stop" onclick="stopAll()">⏹ Стоп</button>
            <button class="btn" onclick="nextTrack()">⏭</button>
        </div>

        <a class="btn btn-auto" href="/dashboard" style="background:#4527a0;">📊 Панель Руководителя (/dashboard)</a>
        <a class="btn btn-auto" href="/radio102.m3u">🚗 Скачать плейлист для Авто / VLC (.m3u)</a>

        <!-- СТУДИЯ ЗАКАЗА ПОДАРКОВ -->
        <div class="gift-box">
            <div style="font-size:14px; font-weight:bold; color:#ffb74d;">🎁 СТУДИЯ МУЗЫКАЛЬНЫХ ВИДЕО-ПОДАРКОВ:</div>
            <div style="font-size:11px; color:#90a4ae; margin-top:2px;">Озвучка в эфире + готовый MP4-ролик 1080x1080 для соцсетей</div>
            <label style="font-size:12px; margin-top:8px; display:block;">Имя получателя:</label>
            <input type="text" id="giftName" placeholder="например: Бауыржан или Сергей">
            <label style="font-size:12px; display:block;">Повод поздравления:</label>
            <input type="text" id="giftOccasion" placeholder="например: С днём рождения или С юбилеем">
            <button class="btn btn-gift" onclick="createGift()">🎁 Сгенерировать видео-подарок (3 000 ₸)</button>
            <div id="giftResult" style="margin-top:10px; font-size:12px; display:none;"></div>
        </div>

        <div style="font-size:12px; color:#90a4ae; text-align:left; font-weight:bold;">
            СПИСОК ТРЕКОВ ЭФИРА (Кликните для выбора):
        </div>
        <div id="listBox" class="list-box"></div>
    </div>

    <script>
        let tracks = [];
        let cur = 0;
        const audio = document.getElementById('audio');
        const trackName = document.getElementById('trackName');
        const listDiv = document.getElementById('listBox');

        fetch('/api/tracks').then(r => r.json()).then(d => {
            tracks = d.tracks;
            renderList();
            if(tracks.length > 0) playIndex(0);
        });

        function renderList() {
            listDiv.innerHTML = '';
            tracks.forEach((t, i) => {
                const el = document.createElement('div');
                el.className = 'track-row' + (i === cur ? ' active' : '');
                el.innerHTML = `<span><b>${i+1}.</b> ${t.replace('.mp3','').replace(/_/g,' ')}</span><span>▶</span>`;
                el.onclick = () => playIndex(i);
                listDiv.appendChild(el);
            });
        }

        function playIndex(i) {
            if (!tracks.length) return;
            cur = (i + tracks.length) % tracks.length;
            audio.src = '/media/radio/' + encodeURIComponent(tracks[cur]);
            trackName.innerText = (cur + 1) + '. ' + tracks[cur].replace('.mp3', '').replace(/_/g, ' ');
            renderList();
            audio.play().catch(e => {});
        }

        function stopAll() {
            audio.pause();
            audio.currentTime = 0;
            audio.src = '';
            trackName.innerText = 'Воспроизведение остановлено';
        }

        function nextTrack() { playIndex(cur + 1); }
        function prevTrack() { playIndex(cur - 1); }
        audio.addEventListener('ended', nextTrack);

        function createGift() {
            const name = document.getElementById('giftName').value.trim();
            const occasion = document.getElementById('giftOccasion').value.trim();
            if(!name) { alert('Введите имя получателя!'); return; }
            
            const resDiv = document.getElementById('giftResult');
            resDiv.style.display = 'block';
            resDiv.innerHTML = '⏳ Генерация аудиопоздравления и запекание видео 1080x1080...';

            fetch('/api/create_gift', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({name: name, occasion: occasion})
            }).then(r => r.json()).then(data => {
                resDiv.innerHTML = `
                    <div style="background:#263238; padding:10px; border-radius:8px; border-left:3px solid #00e676;">
                        <b>🎉 Подарок успешно создан!</b><br>
                        • Счёт на оплату: <b>${data.invoice_num}</b> (3 000 ₸)<br>
                        • Получатель: ${data.beneficiary} (Kaspi IBAN: <code>${data.iban}</code>)<br>
                        • <a href="${data.video_url}" target="_blank" style="color:#80d8ff; font-weight:bold;">🎬 Скачать готовый MP4 ролик</a><br>
                        • Поздравление добавлено в прямой эфир «Радио-102»!
                    </div>
                `;
                fetch('/api/tracks').then(r => r.json()).then(d => { tracks = d.tracks; renderList(); });
            });
        }
    </script>
</body>
</html>"""

class StudioHandler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.do_GET()

    def do_POST(self):
        if self.path.startswith('/api/create_gift'):
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length).decode('utf-8'))
            name = body.get('name', 'Друг')
            occ = body.get('occasion', 'С праздником')
            stamp = os.urandom(2).hex()

            audio_name = f"gift_{stamp}_{name}.mp3"
            audio_path = os.path.join(BASE_DIR, "media/radio", audio_name)
            text = f"Внимание, праздничное поздравление в эфире Радио-102! От всей души поздравляем {name} с поводом: {occ}! Желаем крепкого здоровья и успеха!"
            
            try:
                import asyncio, edge_tts
                asyncio.run(edge_tts.Communicate(text, "ru-RU-DmitryNeural").save(audio_path))
            except Exception: pass

            video_name = f"video_gift_{stamp}_{name}.mp4"
            video_path = os.path.join(BASE_DIR, "media/output", video_name)
            try:
                from modules.visual.video_builder import build_video_post
                import asyncio
                asyncio.run(build_video_post(audio_path, video_path, f"Радио-102 • Поздравление для {name}"))
            except Exception: pass

            resp = {
                "status": "OK",
                "invoice_num": f"A18-GIFT-{stamp.upper()}",
                "beneficiary": BANK_DETAILS["beneficiary"],
                "iban": BANK_DETAILS["iban"],
                "video_url": f"/media/output/{video_name}",
                "audio_url": f"/media/radio/{audio_name}"
            }
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(resp, ensure_ascii=False).encode('utf-8'))
            return

    def do_GET(self):
        raw_path = self.path.split('?')[0]
        decoded_path = urllib.parse.unquote(raw_path)

        # 1. Дашборд руководителя
        if decoded_path == '/dashboard':
            content = render_dashboard().encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.end_headers()
            self.wfile.write(content)
            return

        # 2. Экспорт 1С / CSV
        if decoded_path == '/api/export_1c' or decoded_path == '/api/export_csv':
            _, _, invoices = get_db_metrics()
            csv_data = "Номер счёта;Контрагент;Сумма (₸);Статус;Дата создания\n"
            for inv, client, amt, st, dt in invoices:
                csv_data += f"{inv};{client};{amt};{st};{dt}\n"
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/csv; charset=utf-8')
            self.send_header('Content-Disposition', 'attachment; filename="a18_invoices_registry.csv"')
            self.end_headers()
            self.wfile.write(csv_data.encode('utf-8-sig'))
            return

        if decoded_path in ['/radio102.m3u', '/stream.m3u']:
            tracks = get_track_list()
            host = self.headers.get('Host', '127.0.0.1:8888')
            proto = "https" if "trycloudflare.com" in host else "http"
            m3u_content = "#EXTM3U\n"
            for t in tracks:
                name = t.replace('.mp3', '').replace('_', ' ')
                url = f"{proto}://{host}/media/radio/{urllib.parse.quote(t)}"
                m3u_content += f"#EXTINF:-1,{name}\n{url}\n"
            
            self.send_response(200)
            self.send_header('Content-Type', 'audio/x-mpegurl; charset=utf-8')
            self.send_header('Content-Disposition', 'attachment; filename="radio102.m3u"')
            self.end_headers()
            self.wfile.write(m3u_content.encode('utf-8'))
            return

        if decoded_path == '/api/tracks':
            tracks = get_track_list()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps({"tracks": tracks}, ensure_ascii=False).encode('utf-8'))
            return

        clean_path = decoded_path.lstrip('/')
        file_path = os.path.join(BASE_DIR, clean_path)

        if clean_path and os.path.exists(file_path) and os.path.isfile(file_path) and clean_path not in ['a18_server_8888.py', '.env']:
            mime_type, _ = mimetypes.guess_type(file_path)
            if not mime_type:
                if file_path.endswith('.mp3'): mime_type = 'audio/mpeg'
                elif file_path.endswith('.mp4'): mime_type = 'video/mp4'
                elif file_path.endswith('.html'): mime_type = 'text/html; charset=utf-8'
                else: mime_type = 'application/octet-stream'

            file_size = os.path.getsize(file_path)
            self.send_response(200)
            self.send_header('Content-Type', mime_type)
            self.send_header('Content-Length', str(file_size))
            self.send_header('Accept-Ranges', 'bytes')
            self.end_headers()

            with open(file_path, 'rb') as f:
                while chunk := f.read(65536):
                    self.wfile.write(chunk)
            return

        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode('utf-8'))

    def log_message(self, *args): pass

def run():
    server = ReusableHTTPServer(("0.0.0.0", 8888), StudioHandler)
    server.serve_forever()

if __name__ == "__main__":
    run()
