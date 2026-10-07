import os, glob, json

web_dir = os.path.expanduser('~/AntiVavilon')
audio_files = []
for ext in ('*.mp3', '*.wav', '*.ogg', '*.m4a', '*.aac'):
    audio_files.extend(glob.glob(f'{web_dir}/**/' + ext, recursive=True))

rel_tracks = [os.path.relpath(f, web_dir) for f in audio_files if not f.endswith('update_radio.py')]
print(f'Индексировано треков в ротацию: {len(rel_tracks)}')

html_path = os.path.join(web_dir, 'index.html')
if not os.path.exists(html_path):
    html_path = os.path.join(web_dir, 'web', 'index.html')

if os.path.exists(html_path):
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()

    js_code = f"""
<script>
window.radioPlaylist = {json.dumps(rel_tracks)};
window.addEventListener('DOMContentLoaded', () => {{
    const audio = document.querySelector('audio');
    if (!audio) return;
    
    function nextTrack() {{
        if (window.radioPlaylist.length === 0) return;
        const idx = Math.floor(Math.random() * window.radioPlaylist.length);
        audio.src = window.radioPlaylist[idx];
        audio.play().catch(() => {{}});
    }}
    
    audio.onended = nextTrack;
    audio.onerror = nextTrack;
}});
</script>
</body>"""

    if 'window.radioPlaylist' in content:
        parts = content.split('<script>\nwindow.radioPlaylist =')
        content = parts[0] + '</body></html>'
    
    content = content.replace('</body>', js_code)
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('✅ Полноценный эфирный движок зафиксирован!')
