import os, glob, json

web_dir = os.path.expanduser('~/AntiVavilon/web')
base_dir = os.path.expanduser('~/AntiVavilon')

# Собираем треки из web/tracks или из всего проекта, создавая симлинки в web/tracks
tracks_dir = os.path.join(web_dir, 'tracks')
os.makedirs(tracks_dir, exist_ok=True)

# Ищем все аудиофайлы в AntiVavilon
all_audio = []
for ext in ('*.mp3', '*.wav', '*.ogg', '*.m4a', '*.aac'):
    all_audio.extend(glob.glob(f'{base_dir}/**/' + ext, recursive=True))

# Делаем символические ссылки в web/tracks для файлов вне web/
for f in all_audio:
    fname = os.path.basename(f)
    dest = os.path.join(tracks_dir, fname)
    if not os.path.exists(dest):
        try:
            os.symlink(f, dest)
        except:
            pass

# Список всех треков, доступных напрямую веб-серверу
web_tracks = [f'/tracks/{os.path.basename(f)}' for f in glob.glob(f'{tracks_dir}/*') if not os.path.isdir(f)]
print(f'Индексировано и доступно веб-серверу треков: {len(web_tracks)}')

# Сохраняем playlist.json
with open(os.path.join(web_dir, 'playlist.json'), 'w', encoding='utf-8') as f:
    json.dump(web_tracks, f, ensure_ascii=False, indent=2)

# Патчим web/index.html с корректными web-путями
html_path = os.path.join(web_dir, 'index.html')
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Очищаем старые инжекты если были
if 'window.radioPlaylist' in content:
    content = content.split('<script>\nwindow.radioPlaylist')[0] + '</body></html>'

patch = f"""
<script>
window.radioPlaylist = {json.dumps(web_tracks)};
window.addEventListener('DOMContentLoaded', () => {{
    const audio = document.querySelector('audio');
    if (!audio) return;

    function playRandom() {{
        if (!window.radioPlaylist.length) return;
        const rand = window.radioPlaylist[Math.floor(Math.random() * window.radioPlaylist.length)];
        audio.src = rand;
        audio.play().catch(e => console.log('Autoplay:', e));
    }}

    audio.onended = playRandom;
    audio.onerror = (e) => {{
        console.warn('Track 404/error, skipping:', audio.src);
        setTimeout(playRandom, 500);
    }};

    // Если плеер пустой или на паузе с ошибкой
    if (!audio.src || audio.src.endsWith('/')) {{
        playRandom();
    }}
}});
</script>
</body></html>"""

content = content.replace('</body></html>', patch).replace('</body>', patch)
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ Пути и ротация исправлены строго под корень веб-сервера!')
