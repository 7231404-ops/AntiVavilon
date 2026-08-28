import os
import subprocess

async def build_video_post(audio_path: str, output_video_path: str, script_text: str = "") -> bool:
    """Генерация квадратного видеопоста 1080x1080 с аудиодорожкой и CTA-плашкой."""
    if not os.path.exists(audio_path):
        return False
        
    os.makedirs(os.path.dirname(output_video_path), exist_ok=True)
    
    # Текст плашки призыва к действию (CTA)
    cta_text = "A18 Systems  •  Автоматизация бизнеса  •  WhatsApp / Telegram"
    
    # FFmpeg: генерация фона, наложение заголовка и нижнего CTA-баннера
    filter_complex = (
        "color=c=0x151726:s=1080x1080:d=10[bg];"
        "[bg]drawbox=y=960:w=1080:h=120:color=black@0.7:t=fill[box];"
        f"[box]drawtext=text='{cta_text}':fontcolor=white:fontsize=28:x=(w-text_w)/2:y=1005[v]"
    )
    
    cmd = [
        "ffmpeg", "-y",
        "-i", audio_path,
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", "0:a",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_video_path
    ]
    
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return res.returncode == 0 and os.path.exists(output_video_path)
