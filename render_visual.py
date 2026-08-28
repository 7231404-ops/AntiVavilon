#!/usr/bin/env python3
import subprocess, os

def render_visual(audio_path, output_video, bg_path="background.jpg", width=1280, height=720):
    if not os.path.exists(bg_path):
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=black:s={width}x{height}:d=1", "-frames:v", "1", bg_path], capture_output=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio_path]).decode().strip())
    # Фон с медленным zoom
    filter_complex = (
        f"[0:v]zoompan=z='min(zoom+0.0005,1.2)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={width}x{height},fade=t=in:st=0:d=2[bg];"
        # Создаём мягкое пятно (альфа-канал гауссово)
        f"color=c=white:s=60x60,geq=r='255':g='255':b='255':a='255*exp(-((X-30)^2+(Y-30)^2)/300)',loop=loop=-1:size=1:start=0,setpts=N/25/TB,split=3[spot1][spot2][spot3];"
        # Три пятна с разными задержками и скоростями
        f"[spot1]setpts=PTS+0.0/TB[s1];[spot2]setpts=PTS+1.5/TB[s2];[spot3]setpts=PTS+3.0/TB[s3];"
        f"[bg][s1]overlay=x='mod(t*40\\,{width*2})-{width}':y='h/2+60*sin(t*0.7)':format=auto[b1];"
        f"[b1][s2]overlay=x='mod(t*55\\,{width*2})-{width}':y='h/2-80*cos(t*0.9)':format=auto[b2];"
        f"[b2][s3]overlay=x='mod(t*30\\,{width*2})-{width}':y='h/2+100*sin(t*1.1)':format=auto,format=yuv420p[v]"
    )
    cmd = ["ffmpeg", "-y", "-loop", "1", "-i", bg_path, "-i", audio_path, "-filter_complex", filter_complex,
           "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "fast", "-crf", "23",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-pix_fmt", "yuv420p", output_video]
    print("[VISUAL CMD]", " ".join(cmd))
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Использование: python render_visual.py audio.wav output.mp4 [background.jpg]")
    else:
        bg = sys.argv[3] if len(sys.argv) > 3 else "background.jpg"
        render_visual(sys.argv[1], sys.argv[2], bg)
