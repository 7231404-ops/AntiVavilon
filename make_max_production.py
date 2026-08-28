import subprocess
import os
import edge_tts
import asyncio
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
OUTPUTS_DIR = BASE_DIR / "outputs"
AUDIO_DIR = BASE_DIR / "audio_tracks"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# 1. Генерация реплик
lines = [
    ("v1.mp3", "ru-RU-DmitryNeural", "-10Hz", "Ночной русский лес. Древние силы пробуждаются."),
    ("v2.mp3", "ru-RU-DmitryNeural", "-15Hz", "Кощей глядит во тьму: зеленый огонь надвигается."),
    ("v3.mp3", "ru-RU-SvetlanaNeural", "+5Hz", "Кикимора чует неладное! Беда идет!"),
    ("v4.mp3", "ru-RU-DmitryNeural", "+0Hz", "Но на печи выезжает Емеля. Спокоен, как гранит."),
    ("v5.mp3", "ru-RU-DmitryNeural", "-10Hz", "Анти-Вавилон. Сказка нового времени.")
]

async def gen_voice():
    print("[*] Генерация озвучки...")
    for fn, voice, pitch, txt in lines:
        c = edge_tts.Communicate(txt, voice, pitch=pitch)
        await c.save(str(AUDIO_DIR / fn))

asyncio.run(gen_voice())

# Склейка голоса
concat_txt = AUDIO_DIR / "concat_v.txt"
with open(concat_txt, "w", encoding="utf-8") as f:
    for fn, _, _, _ in lines:
        f.write(f"file '{(AUDIO_DIR / fn).resolve()}'\n")

v_merged = AUDIO_DIR / "v_merged.mp3"
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(v_merged)], capture_output=True)

probe = subprocess.run(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(v_merged)],
    capture_output=True, text=True
)
voice_len = float(probe.stdout.strip()) if probe.stdout.strip() else 24.0
total_dur = int(voice_len + 4.0)
dur_scene = round(total_dur / 7, 2)
fps = 25
frames_per_scene = int(dur_scene * fps)

print(f"[*] Хронометраж: {total_dur} сек. (по {dur_scene} сек на сцену)")

# 2. Анимация камеры (Кен Бёрнс) для каждой сцены
scene_defs = [
    ("scene_01.png", "min(zoom+0.0012,1.25)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    ("scene_02.png", "1.15", "(in_time/d)*(iw-iw/zoom)", "ih/2-(ih/zoom/2)"),
    ("scene_03.png", "1.15", "(1-in_time/d)*(iw-iw/zoom)", "ih/2-(ih/zoom/2)"),
    ("scene_04.png", "min(zoom+0.002,1.35)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    ("scene_05.png", "1.15", "iw/2-(iw/zoom/2)", "(1-in_time/d)*(ih-ih/zoom)"),
    ("scene_06.png", "min(zoom+0.0015,1.2)", "(iw/2-(iw/zoom/2))+sin(on/5)*6", "ih/2-(ih/zoom/2)"),
    ("final.png", "max(1.3-0.0012*on,1.0)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)")
]

rendered_clips = []
print("[*] Рендер кинематографических клипов...")

for idx, (img_name, z_expr, x_expr, y_expr) in enumerate(scene_defs):
    in_img = OUTPUTS_DIR / img_name
    out_clip = OUTPUTS_DIR / f"clip_{idx}.mp4"
    
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(in_img),
        "-vf", f"scale=1920:1080,zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames_per_scene}:s=1280x720:fps={fps},curves=preset=strong_contrast",
        "-c:v", "libx264", "-t", str(dur_scene), "-pix_fmt", "yuv420p",
        str(out_clip)
    ]
    subprocess.run(cmd, capture_output=True)
    rendered_clips.append(out_clip)
    print(f"  [+] Сцена {idx+1}/7 готова: {img_name}")

# Склейка видеоклипов
clips_list = OUTPUTS_DIR / "clips_concat.txt"
with open(clips_list, "w", encoding="utf-8") as f:
    for c in rendered_clips:
        f.write(f"file '{c.resolve()}'\n")

raw_video = OUTPUTS_DIR / "raw_video.mp4"
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(clips_list), "-c", "copy", str(raw_video)], capture_output=True)

# 3. Финальный мастеринг: Кинокаше 2.39:1 + Стереозвук
final_max_video = OUTPUTS_DIR / "AntiVavilon_ULTRA.mp4"
print("[*] Финальный грейдинг и мастеринг...")

cmd_final = [
    "ffmpeg", "-y",
    "-i", str(raw_video),
    "-i", str(v_merged),
    "-filter_complex",
    f"\
    [0:v]drawbox=y=0:h=45:color=black:t=fill,drawbox=y=675:h=45:color=black:t=fill[v_cinematic]; \
    anoisesrc=d={total_dur}:c=pink:r=44100:a=0.08,bandpass=f=550:width_type=h:w=350[wind]; \
    sine=f=110:d={total_dur},volume=0.18[bass]; \
    sine=f=220:d={total_dur},volume=0.12[mid]; \
    [wind][bass][mid]amix=inputs=3[music]; \
    [1:a]volume=2.0,apad=whole_dur={total_dur}[speech]; \
    [music][speech]amix=inputs=2:duration=first,afade=t=in:ss=0:d=1.5,afade=t=out:st={total_dur-2}:d=2,aformat=channel_layouts=stereo[aout]",
    "-map", "[v_cinematic]",
    "-map", "[aout]",
    "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "256k",
    "-t", str(total_dur),
    str(final_max_video)
]

res = subprocess.run(cmd_final, capture_output=True, text=True)
if res.returncode == 0:
    print(f"\n[OK] ФИЛЬМ ГОТОВ: {final_max_video}")
    os.system(f"cp {final_max_video} /sdcard/Download/ 2>/dev/null || true")
    print("[+] Файл скопирован в /sdcard/Download/AntiVavilon_ULTRA.mp4")
else:
    print(f"[!] Ошибка сборки: {res.stderr}")
