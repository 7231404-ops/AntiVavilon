import os
import sys
import re
import requests

BASE_DIR = os.path.expanduser('~/AntiVavilon/media/radio')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': '*/*',
    'Referer': 'https://suno.com/'
}

def parse_song_id(url_input):
    url_input = url_input.strip().rstrip('/')
    # 1. Пробуем вытащить классический UUID (8-4-4-4-12)
    uuid_match = re.search(r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', url_input, re.I)
    if uuid_match:
        return uuid_match.group(1)
    # 2. Берем последний элемент пути URL
    clean_path = url_input.split('?')[0]
    last_segment = clean_path.split('/')[-1]
    return last_segment if last_segment else None

def download_suno_song(url_input, category="comedy"):
    song_id = parse_song_id(url_input)
    if not song_id:
        print("[!] Ошибка: Не удалось распарсить ID трека.")
        return None

    out_dir = os.path.join(BASE_DIR, category)
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, f"suno_{song_id[:8]}.mp3")

    print(f"[🎶 SUNO] Извлечен ID: {song_id} | Категория: [{category}]")

    # Перебор CDN эндпоинтов
    cdn_sources = [
        f"https://audiopipe.suno.ai/v1/change_v2/{song_id}.mp3",
        f"https://cdn1.suno.ai/{song_id}.mp3"
    ]

    for stream_url in cdn_sources:
        try:
            res = requests.get(stream_url, headers=HEADERS, stream=True, timeout=15)
            if res.status_code == 200:
                with open(out_file, 'wb') as f:
                    for chunk in res.iter_content(chunk_size=16384):
                        f.write(chunk)
                print(f"[✓ SUNO] Успешно скачано в эфир: {os.path.basename(out_file)}")
                return out_file
        except Exception:
            continue

    # Резервный способ через curl напрямую
    print("[!] CDN прямого запроса заблокирован. Запуск curl-фоллбэка...")
    cmd = f'curl -s -L -A "{HEADERS["User-Agent"]}" -o "{out_file}" "https://cdn1.suno.ai/{song_id}.mp3"'
    os.system(cmd)
    
    if os.path.exists(out_file) and os.path.getsize(out_file) > 10000:
        print(f"[✓ SUNO] Трек успешно загружен через curl: {os.path.basename(out_file)}")
        return out_file

    print("[!] Ошибка: Не удалось получить аудиофайл. Проверьте валидность ссылки.")
    return None

if __name__ == '__main__':
    if len(sys.argv) > 1:
        download_suno_song(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "comedy")
    else:
        print("Использование: python3 suno_downloader.py <URL_ИЛИ_ID_SUNO> [comedy/covers/tracks]")
