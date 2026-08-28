import os
import re
import requests

PROFILE_URL = "https://suno.com/@7231404"
BASE_DIR = os.path.expanduser('~/AntiVavilon/media/radio/comedy')
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Referer': 'https://suno.com/'
}

def auto_fetch():
    os.makedirs(BASE_DIR, exist_ok=True)
    print(f"[🔎 SUNO SCANNER] Сканирование профиля {PROFILE_URL}...")
    
    try:
        res = requests.get(PROFILE_URL, headers=HEADERS, timeout=15)
        if res.status_code != 200:
            print(f"[!] Ошибка открытия профиля: HTTP {res.status_code}")
            return
            
        uuids = list(set(re.findall(r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', res.text, re.I)))
        if not uuids:
            print("[!] UUID не найдены.")
            return

        print(f"[✓ SUNO SCANNER] Найдено объектов: {len(uuids)}")

        for song_id in uuids:
            out_file = os.path.join(BASE_DIR, f"suno_{song_id[:8]}.mp3")
            if os.path.exists(out_file) and os.path.getsize(out_file) > 10000:
                print(f"[•] Трек {song_id[:8]} уже скачан, пропуск.")
                continue

            print(f"[⬇️ SUNO] Скачивание {song_id[:8]}...")
            
            # Перебор всех CDN-зеркал Suno
            cdn_urls = [
                f"https://cdn1.suno.ai/{song_id}.mp3",
                f"https://cdn2.suno.ai/{song_id}.mp3",
                f"https://audiopipe.suno.ai/v1/change_v2/{song_id}.mp3"
            ]
            
            downloaded = False
            for url in cdn_urls:
                try:
                    r = requests.get(url, headers=HEADERS, stream=True, timeout=15)
                    if r.status_code == 200 and int(r.headers.get('content-length', len(r.content))) > 10000:
                        with open(out_file, 'wb') as f:
                            f.write(r.content)
                        print(f"[✓ SUCCESS] Скачан в эфир с {url.split('/')[2]}: {os.path.basename(out_file)}")
                        downloaded = True
                        break
                except Exception:
                    continue

            if not downloaded:
                # Резервный вызов curl
                cmd = f'curl -s -L -A "{HEADERS["User-Agent"]}" -o "{out_file}" "https://cdn1.suno.ai/{song_id}.mp3"'
                os.system(cmd)
                if os.path.exists(out_file) and os.path.getsize(out_file) > 10000:
                    print(f"[✓ CURL SUCCESS] Скачан через curl: {os.path.basename(out_file)}")
                else:
                    if os.path.exists(out_file): os.remove(out_file)
                    print(f"[!] {song_id[:8]} — не является аудиофайлом (служебный UUID)")

    except Exception as e:
        print(f"[!] Ошибка сканирования: {e}")

if __name__ == '__main__':
    auto_fetch()
