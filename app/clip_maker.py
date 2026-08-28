import subprocess
import os
import logging
from pathlib import Path

logger = logging.getLogger("sales_bot")

def generate_video_clip(audio_path: Path, image_path: Path, output_path: Path) -> bool:
    """
    Собирает MP3 и JPG в MP4 видео с анимированной бирюзовой волной.
    """
    if not audio_path.exists() or not image_path.exists():
        logger.error(f"Ошибка клипмейкера: файлы не найдены. Аудио: {audio_path.exists()}, Фото: {image_path.exists()}")
        return False
        
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(image_path),
        "-i", str(audio_path),
        "-filter_complex", "[1:a]showwaves=s=1280x360:mode=line:colors=cyan[wave];[wave]colorkey=black:0.01:0.01[transparent];[0:v][transparent]overlay=x=0:y=H-h:shortest=1[v]",
        "-map", "[v]", "-map", 1:a,
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-shortest", str(output_path)
    ]
    
    try:
        logger.info(f"Запуск рендеринга клипа для {audio_path.name}...")
        # Запускаем ffmpeg в скрытом режиме
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        logger.info(f"Клип успешно создан: {output_path.name}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Критическая ошибка FFmpeg при сборке клипа: {e.stderr}")
        return False
