import asyncio
import subprocess
import os
import edge_tts
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
OUTPUTS_DIR = BASE_DIR / "outputs"
AUDIO_DIR = BASE_DIR / "audio_tracks"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# 1. Синтез реплик с естественными паузами
lines = [
    ("voice_01.mp3", "ru-RU-DmitryNeural", "-10Hz", "Ночной русский лес. Древние силы пробуждаются."),
    ("voice_02.mp3", "ru-RU-DmitryNeural", "-15Hz", "Кощей глядит во тьму: зеленый огонь надвигается."),
    ("voice_03.mp3", "ru-RU-SvetlanaNeural", "+5Hz", "Кикимора чует неладное! Беда идет!"),
    ("voice_04.mp3", "ru-RU-DmitryNeural", "+0Hz", "Но на печи выезжает Емеля. Спокоен, как гранит."),
    ("voice_05.mp3", "ru-RU-DmitryNeural", "-10Hz", "Анти-Вавилон. Сказка нового времени.")
]

async def generate_speech():
    print("[*] Генерация озвучки...")
    for filename, voice, pitch, text in lines:
        out_path = AUDIO_DIR / filename
        communicate = edge_tts.Communicate(text, voice, pitch=pitch, rate="+0%")
        await communicate.save(str(out_path))

asyncio.run(generate_speech())

# 2. Объединение речи с добавлением тишины в конце (чтобы не обрывалось)
concat_list = AUDIO_DIR / "concat_voice.txt"
with open(concat_list, "w", encoding="utf-8") as f:
    for filename, _, _, _ in lines:
        f.write(f"file '{(AUDIO_DIR / filename).resolve()}'\n")

merged_voice = AUDIO_DIR / "voice_merged.mp3"
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(merged_voice)], capture_output=True)

# Узнаем точную длительность озвучки
probe = subprocess.run(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(merged_voice)],
    capture_output=True, text=True
)
voice_dur = float(probe.stdout.strip()) if probe.stdout.strip() else 22.0
total_dur = int(voice_dur + 4.0)  # +4 секунды запаса в финале для плавного затухания
print(f"[*] Длительность голоса: {voice_dur:.1f} сек. Длительность фильма: {total_dur} сек.")

# 3. Сборка видеоряда с динамическим наплывом камеры (Зум 4 секунды на сцену)
scenes = ["scene_01.png", "scene_02.png", "scene_03.png", "scene_04.png", "scene_05.png", "scene_06.png", "final.png"]
per_scene_dur = round(total_dur / len(scenes), 2)

concat_video_list = OUTPUTS_DIR / "concat_dynamic.txt"
with open(concat_video_list, "w", encoding="utf-8") as f:
    for sc in scenes:
        f.write(f"file '{(OUTPUTS_DIR / sc).resolve()}'\n")
        f.write(f"duration {per_scene_dur}\n")
    f.write(f"file '{(OUTPUTS_DIR / scenes[-1]).resolve()}'\n")

final_video = OUTPUTS_DIR / "AntiVavilon_Voice_Master.mp4"

print("[*] Рендер динамического видеоряда и сведение звука...")
cmd = [
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0", "-i", str(concat_video_list),
    "-i", str(merged_voice),
    "-filter_complex",
    f"\
    [0:v]fps=25,scale=1280:720,zoompan=z='min(zoom+0.0015,1.15)':d=125:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1280x720[v動]; \
    anoisesrc=d={total_dur}:c=pink:r=44100:a=0.08,bandpass=f=600:width_type=h:w=400[wind]; \
    sine=f=180:d={total_dur},volume=0.15[sub]; \
    [wind][sub]amix=inputs=2[music]; \
    [1:a]volume=1.9,apad=whole_dur={total_dur}[voice]; \
    [music][voice]amix=inputs=2:duration=first,afade=t=in:ss=0:d=1,afade=t=out:st={total_dur-2}:d=2,aformat=channel_layouts=stereo[aout]",
    "-map", "[v動]",
    "-map", "[aout]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k",
    "-t", str(total_dur),
    str(final_video)
]

res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode == 0:
    print(f"\n[OK] Фильм обновлен с динамической камерой и полным звуком: {final_video}")
    os.system(f"cp {final_video} /sdcard/Download/ 2>/dev/null || true")
    print("[+] Файл скопирован в /sdcard/Download/")
else:
    print(f"[!] Ошибка ffmpeg: {res.stderr}")
