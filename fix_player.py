import os, json

web_dir = os.path.expanduser('~/AntiVavilon/web')
json_path = os.path.join(web_dir, 'playlist.json')

with open(json_path, 'r', encoding='utf-8') as f:
    playlist = json.load(f)

speech_keywords = ['спекткаль', 'кухонный', 'анонс', 'голос', 'речь', 'джингл', 'радио', 'radio', 'pasport', 'паспорт', 'разговор', 'сказка', 'аудиокнига', 'дикторы']
music_keywords = ['ambient', 'music', 'музыка', 'track', 'song', '432hz', 'beat', 'фон', 'подложка', 'инструментал']

speech_list = []
music_list = []

for track in playlist:
    clean_track = track.lstrip('/')
    full_path = os.path.join(web_dir, clean_track)
    if not os.path.exists(full_path) or os.path.getsize(full_path) == 0:
        continue
    
    name = os.path.basename(clean_track).lower()
    if any(k in name for k in speech_keywords):
        speech_list.append(clean_track)
    elif any(k in name for k in music_keywords):
        music_list.append(clean_track)
    else:
        size_mb = os.path.getsize(full_path) / (1024 * 1024)
        if size_mb < 2.5:
            speech_list.append(clean_track)
        else:
            music_list.append(clean_track)

html_path = os.path.join(web_dir, 'index.html')
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Вычищаем любые предыдущие внедренные скрипты ротатора
markers = ['<script id="a18-rotator">', '<script>\nwindow.radioPlaylist', '<script>\nwindow.speechTracks']
for m in markers:
    if m in content:
        content = content.split(m)[0] + '</body></html>'

patch = f"""<script id="a18-rotator">
window.speechTracks = {json.dumps(speech_list)};
window.musicTracks = {json.dumps(music_list)};
window.playIndex = 0;

window.addEventListener('load', () => {{
    let audio = document.querySelector('audio');
    if (!audio) {{
        audio = document.createElement('audio');
        audio.controls = true;
        document.body.prepend(audio);
    }}

    // Индикатор статуса
    let info = document.getElementById('a18-info');
    if (!info) {{
        info = document.createElement('div');
        info.id = 'a18-info';
        info.style.cssText = 'position:fixed;bottom:10px;left:10px;background:#111;color:#0f0;padding:8px 12px;border:1px solid #0f0;font-family:monospace;font-size:12px;z-index:99999;border-radius:4px;';
        document.body.appendChild(info);
    }}

    function nextTrack() {{
        let nextSrc = '';
        let type = '';
        
        // Ротация 2 музыки -> 1 речь
        if (window.playIndex % 3 === 2 && window.speechTracks.length > 0) {{
            nextSrc = window.speechTracks[Math.floor(Math.random() * window.speechTracks.length)];
            type = '🎙 РЕЧЬ';
        }} else if (window.musicTracks.length > 0) {{
            nextSrc = window.musicTracks[Math.floor(Math.random() * window.musicTracks.length)];
            type = '🎵 МУЗЫКА';
        }} else {{
            nextSrc = window.speechTracks[Math.floor(Math.random() * window.speechTracks.length)];
            type = '🎙 ЭФИР';
        }}
        
        window.playIndex++;
        info.innerText = `[${{type}}] ${{nextSrc.split('/').pop()}}`;
        audio.src = nextSrc;
        audio.play().catch(e => {{
            info.innerText = `Нажмите Play для старта`;
        }});
    }}

    audio.onended = () => {{
        setTimeout(nextTrack, 300);
    }};

    audio.onerror = (e) => {{
        console.warn('Ошибка трека, пропуск...', e);
        setTimeout(nextTrack, 1000);
    }};

    // Блокируем ошибки от старых кнопок
    window.onerror = function(msg, url, line) {{
        console.log('Подавление ошибки UI:', msg);
        return true;
    }};

    // Первоначальный старт
    nextTrack();
}});
</script>
</body></html>"""

content = content.replace('</body></html>', patch).replace('</body>', patch)

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(content)

print(f"✅ Плеер обновлен: музыка={len(music_list)}, речь={len(speech_list)}")
