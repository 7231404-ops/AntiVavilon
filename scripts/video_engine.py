import os
import requests
from pathlib import Path
import replicate

OUT_DIR = Path.home() / "AntiVavilon" / "media"
OUT_DIR.mkdir(parents=True, exist_ok=True)

def generate_ai_video(prompt: str, filename: str = "output.mp4") -> Path:
    print(f"[+] Отправка промпта: {prompt[:50]}...")
    
    output = replicate.run(
        "alibaba/wan-3",
        input={
            "prompt": prompt,
            "aspect_ratio": "9:16",
            "resolution": "480p",
            "duration": 5
        }
    )

    video_url = output if isinstance(output, str) else str(output)
    dest_path = OUT_DIR / filename
    
    print(f"[+] Скачивание видео: {video_url}")
    res = requests.get(video_url, stream=True)
    res.raise_for_status()
    with open(dest_path, "wb") as f:
        for chunk in res.iter_content(chunk_size=8192):
            f.write(chunk)

    print(f"[+] Сохранено: {dest_path}")
    return dest_path

if __name__ == "__main__":
    prompt = "A massive shark glides silently through deep blue ocean, sunlight rippling on coral reef"
    generate_ai_video(prompt, "shark_test.mp4")
