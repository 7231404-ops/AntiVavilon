import os
import subprocess

MEDIA_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/media")
VIDEO_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/videos")
os.makedirs(VIDEO_DIR, exist_ok=True)

def generate_video(audio_filename, title_text, output_filename):
    audio_path = os.path.join(MEDIA_DIR, audio_filename)
    output_path = os.path.join(VIDEO_DIR, output_filename)
    
    if not os.path.exists(audio_path):
        print(f"❌ Файл не найден: {audio_path}")
        return

    print(f"🎬 Сборка видео из {audio_filename}...")
    
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=0x10141d:s=1080x1920:r=25",
        "-i", audio_path,
        "-filter_complex",
        "[1:a]showwaves=s=900x250:mode=line:colors=0x00ffcc[vwave];"
        "[0:v][vwave]overlay=(W-w)/2:(H-h)/2[vbg];"
        f"[vbg]drawtext=text='A18 CORE | АНТИВАВИЛОН':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=300,"
        f"drawtext=text='{title_text}':fontcolor=0x00ffcc:fontsize=36:x=(w-text_w)/2:y=400[vout]",
        "-map", "[vout]",
        "-map", "1:a",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        "-shortest",
        output_path
    ]
    
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"✅ Видео готово: {output_path}")

if __name__ == "__main__":
    generate_video("07_agi_preparation_ru.mp3", "КАК ПОДГОТОВИТЬСЯ К AGI?", "agi_preparation_tiktok.mp4")
