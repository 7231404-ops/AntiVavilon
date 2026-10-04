import urllib.parse
from pathlib import Path
import requests

OUT_DIR = Path.home() / "AntiVavilon" / "media"
OUT_DIR.mkdir(parents=True, exist_ok=True)

def generate_visual(prompt: str, filename: str = "shark_frame.jpg") -> Path:
    dest_path = OUT_DIR / filename
    print(f"[+] Запрос генерации: {prompt[:40]}...")
    
    encoded = urllib.parse.quote(prompt)
    # Используем публичный прямой шлюз без токенов
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=720&height=1280&seed=42&nologo=true"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36"
    }
    
    try:
        res = requests.get(url, headers=headers, timeout=60)
        if res.status_code == 200 and len(res.content) > 1000:
            dest_path.write_bytes(res.content)
            print(f"[+] Готово! Сохранено: {dest_path} ({len(res.content)} байт)")
            return dest_path
        else:
            print(f"[!] Сервер ответил статусом: {res.status_code}")
    except Exception as e:
        print(f"[!] Ошибка подключения: {e}")
        
    return dest_path

if __name__ == "__main__":
    generate_visual("majestic shark underwater deep blue ocean sunlight rays 8k")
