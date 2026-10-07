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
    name = os.path.basename(track).lower()
    full_path = os.path.join(web_dir, track.lstrip('/'))
    if not os.path.exists(full_path) or os.path.getsize(full_path) == 0:
        continue
    
    if any(k in name for k in speech_keywords):
        speech_list.append(track)
    elif any(k in name for k in music_keywords):
        music_list.append(track)
    else:
        size_mb = os.path.getsize(full_path) / (1024 * 1024)
        if size_mb < 2.5:
            speech_list.append(track)
        else:
            music_list.append(track)

html_path = os.path.join(web_dir, 'index.html')
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Очищаем старые инжекты
for marker in ['<script>\nwindow.radioPlaylist', '<script>\nwindow.speechTracks']:
    if marker in content:
        content = content.split(marker)[0] + '</body></html>'

patch = f"""
<script>
window.speechTracks = {json.dumps(speech_list)};
window.musicTracks = {json.dumps(music_list)};
window.playCount = 0;

window.addEventListener('DOMContentLoaded', () => {{
    const audio = document.querySelector('audio');
    if (!audio) return;

    function playFormat() {{
        let track = '';
        // Формула 2 Музыки -> 1 Речь
        if (window.playCount % 3 === 2 && window.speechTracks.length > 0) {{
            track = window.speechTracks[Math.floor(Math.random() * window.speechTracks.length)];
        }} else if (window.musicTracks.length > 0) {{
            track = window.musicTracks[Math.floor(Math.random() * window.musicTracks.length)];
        }} else {{
            track = window.speechTracks[Math.floor(Math.random() * window.speechTracks.length)];
        }}
        window.playCount++;
        audio.src = track;
        audio.play().catch(e => console.log('Autoplay:', e));
    }}

    audio.onended = playFormat;
    audio.onerror = () => setTimeout(playFormat, 500);

    if (!audio.src || audio.src.endsWith('/')) {{
        playFormat();
    }}
}});
</script>
</body></html>"""

content = content.replace('</body></html>', patch).replace('</body>', patch)
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ Музыкально-развлекательный ротатор настроен!')
print(f'Музыкальный пул: {len(music_list)} | Речевой пул: {len(speech_list)}')
