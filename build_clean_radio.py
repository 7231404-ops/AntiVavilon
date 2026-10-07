import os
import json
import urllib.parse

base_dir = os.path.expanduser('~/AntiVavilon')
web_dir = os.path.join(base_dir, 'web')
os.makedirs(web_dir, exist_ok=True)

# 1. Создаем симлинки на директории в web, чтобы плеер мог их воспроизводить
link_map = {
    'music': os.path.join(base_dir, 'music'),
    'media': os.path.join(base_dir, 'media'),
    'studio': os.path.join(base_dir, 'studio'),
    'news_weather': os.path.join(base_dir, 'news_weather'),
    'commercial': os.path.join(base_dir, 'commercial')
}

for name, target in link_map.items():
    link_path = os.path.join(web_dir, name)
    if os.path.exists(target) and not os.path.exists(link_path):
        try:
            os.symlink(target, link_path)
        except Exception:
            pass

# 2. Пул МУЗЫКИ: собираем файлы из каталогов музыки
music_tracks = []
music_dirs = [
    os.path.join(base_dir, 'music', 'tracks'),
    os.path.join(base_dir, 'music'),
    os.path.join(base_dir, 'media', 'radio', 'music'),
    os.path.join(base_dir, 'media', 'music', 'songs')
]

for d in music_dirs:
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.lower().endswith('.mp3'):
                fp = os.path.join(d, f)
                if os.path.getsize(fp) > 0:
                    rel_to_base = os.path.relpath(fp, base_dir)
                    url_path = urllib.parse.quote(rel_to_base)
                    music_tracks.append(url_path)

# Ограничиваем эталонным золотым пулом (~62 трека)
if len(music_tracks) > 62:
    music_tracks = sorted(list(set(music_tracks)))[:62]

# 3. Пул РЕЧИ: свежие новости, сводки, джинглы, вставки
speech_tracks = []

# Свежий выпуск погоды и новостей Костаная — приоритетный
today_news = os.path.join(web_dir, '03_news_kostanay_ru.mp3')
if os.path.exists(today_news) and os.path.getsize(today_news) > 0:
    speech_tracks.append('03_news_kostanay_ru.mp3')

speech_dirs = [
    os.path.join(base_dir, 'modules', 'radio102', 'media'),
    os.path.join(base_dir, 'news_weather'),
    os.path.join(base_dir, 'media', 'radio'),
    os.path.join(base_dir, 'studio', 'voice'),
    os.path.join(base_dir, 'commercial'),
    os.path.join(base_dir, 'music', 'jingles'),
    os.path.join(base_dir, 'media', 'cache')
]

for d in speech_dirs:
    if os.path.isdir(d):
        for root, _, files in os.walk(d):
            for f in files:
                if f.lower().endswith('.mp3'):
                    fp = os.path.join(root, f)
                    if os.path.getsize(fp) > 0:
                        rel_to_base = os.path.relpath(fp, base_dir)
                        url_path = urllib.parse.quote(rel_to_base)
                        if url_path not in speech_tracks:
                            speech_tracks.append(url_path)

speech_tracks = list(dict.fromkeys(speech_tracks))

# 4. Генерация веб-интерфейса index.html
html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Радио-102 | A18 Systems Костанай</title>
<style>
  body {{
    background: #0f141c;
    color: #e2e8f0;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    margin: 0;
    padding: 20px;
    box-sizing: border-box;
  }}
  .card {{
    background: #182232;
    border: 1px solid #2d3b55;
    border-radius: 14px;
    padding: 24px;
    max-width: 480px;
    width: 100%;
    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    text-align: center;
  }}
  h1 {{ font-size: 20px; margin: 0 0 8px; color: #38bdf8; letter-spacing: 1px; }}
  .status-badge {{
    display: inline-block;
    padding: 4px 10px;
    border-radius: 20px;
    background: rgba(34, 197, 94, 0.15);
    color: #4ade80;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 16px;
  }}
  .track-card {{
    background: #0d131f;
    border: 1px solid #1e293b;
    border-radius: 8px;
    padding: 12px;
    margin-bottom: 16px;
    min-height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: monospace;
    font-size: 13px;
    color: #cbd5e1;
    word-break: break-all;
  }}
  audio {{ width: 100%; outline: none; margin-bottom: 15px; }}
  button {{
    width: 100%;
    background: #2563eb;
    color: white;
    border: none;
    padding: 14px;
    border-radius: 8px;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
  }}
  button:active {{ background: #1d4ed8; }}
  #debugLog {{
    margin-top: 15px;
    font-family: monospace;
    font-size: 11px;
    color: #94a3b8;
    text-align: left;
    max-height: 80px;
    overflow-y: auto;
    border-top: 1px solid #1e293b;
    padding-top: 8px;
  }}
</style>
</head>
<body>
<div class="card">
  <h1>A18 // РАДИО-102</h1>
  <div class="status-badge">● ЭФИР 2:1 ({len(music_tracks)} Муз / {len(speech_tracks)} Речь)</div>
  <div class="track-card" id="trackName">Инициализация...</div>
  <audio id="player" controls preload="auto"></audio>
  <button id="nextBtn" onclick="playNext()">⏭ Следующий трек</button>
  <div id="debugLog"></div>
</div>

<script>
const music = {json.dumps(music_tracks)};
const speech = {json.dumps(speech_tracks)};
let playCount = 0;
const player = document.getElementById('player');
const label = document.getElementById('trackName');
const debug = document.getElementById('debugLog');

function log(msg) {{
  debug.innerHTML = `[${{new Date().toLocaleTimeString()}}] ${{msg}}<br>` + debug.innerHTML;
}}

function playNext() {{
  let selected = '';
  let tag = '';

  // Сетка: 2 музыки -> 1 речь
  if (playCount % 3 === 2 && speech.length > 0) {{
    selected = speech[Math.floor(Math.random() * speech.length)];
    tag = '[🎙 РЕЧЬ]';
  }} else if (music.length > 0) {{
    selected = music[Math.floor(Math.random() * music.length)];
    tag = '[🎵 МУЗЫКА]';
  }} else {{
    selected = speech[Math.floor(Math.random() * speech.length)];
    tag = '[🎙 ЭФИР]';
  }}

  playCount++;
  const name = decodeURIComponent(selected.split('/').pop());
  label.innerText = `${{tag}} ${{name}}`;
  player.src = selected;
  log(`Старт: ${{tag}} ${{name}}`);

  player.play().catch(err => {{
    log('Нажмите Play для запуска');
  }});
}}

player.onended = () => {{
  setTimeout(playNext, 200);
}};

player.onerror = () => {{
  log('Пропуск недоступного файла...');
  setTimeout(playNext, 500);
}};

window.onload = () => {{
  playNext();
}};
</script>
</body>
</html>"""

with open(os.path.join(web_dir, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"✅ Готово! Сетка собрана: Музыка = {len(music_tracks)}, Речь = {len(speech_tracks)}")
