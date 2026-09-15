import os
import glob
import subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon')
PLAYLIST_DIR = os.path.join(BASE_DIR, 'media/playlist')
TEASERS_DIR = os.path.join(BASE_DIR, 'media/teasers')
JINGLE_PATH = os.path.join(BASE_DIR, 'media/jingles/day/jingle_day.mp3')

os.makedirs(TEASERS_DIR, exist_ok=True)

def generate_teaser():
    tracks = sorted(glob.glob(os.path.join(PLAYLIST_DIR, "*.mp3")), key=os.path.getmtime, reverse=True)
    if not tracks:
        print("❌ Нет треков для нарезки тизера.")
        return None

    src_track = tracks[0]
    track_name = os.path.basename(src_track).replace(".mp3", "")
    out_teaser = os.path.join(TEASERS_DIR, f"teaser_{track_name}.mp3")

    # Вырезаем 30 секунд с 10-й секунды, делаем fade-in/fade-out
    cmd = [
        "ffmpeg", "-y",
        "-ss", "00:00:10",
        "-t", "30",
        "-i", src_track,
        "-af", "afade=t=in:ss=0:d=2,afade=t=out:st=28:d=2",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        out_teaser
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"✅ Промо-тизер готов: {out_teaser}")
    return out_teaser

if __name__ == "__main__":
    generate_teaser()
