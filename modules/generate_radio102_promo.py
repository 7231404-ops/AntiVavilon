import math
import wave
import struct
import subprocess
from pathlib import Path

DURATION_SEC = 10
SAMPLE_RATE = 44100
BASE_FREQ = 432.0

OUT_DIR = Path.home() / "AntiVavilon" / "reports" / "media"
OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIO_RAW = OUT_DIR / "radio102_audio_432hz.wav"
FINAL_PROMO = OUT_DIR / "radio102_promo_432hz.mp4"

print("🎵 1. Синтез гармонического аккорда 432 Гц...")
audio_frames = []
for i in range(int(DURATION_SEC * SAMPLE_RATE)):
    t = i / SAMPLE_RATE
    envelope = t if t < 1.0 else (max(0.0, (DURATION_SEC - t) / 1.5) if t > (DURATION_SEC - 1.5) else 1.0)
    
    # 432 Гц + обертон 864 Гц + квинта 648 Гц
    val = 0.5 * math.sin(2 * math.pi * BASE_FREQ * t)
    val += 0.25 * math.sin(2 * math.pi * (BASE_FREQ * 1.5) * t)
    val += 0.15 * math.sin(2 * math.pi * (BASE_FREQ * 2.0) * t)
    val *= (0.85 + 0.15 * math.sin(2 * math.pi * 0.2 * t)) * envelope
    
    int_sample = int(val * 32767 * 0.7)
    audio_frames.append(struct.pack('<h', int_sample))

with wave.open(str(AUDIO_RAW), 'w') as wav_file:
    wav_file.setnchannels(1)
    wav_file.setsampwidth(2)
    wav_file.setframerate(SAMPLE_RATE)
    wav_file.writeframes(b''.join(audio_frames))

print("🎬 2. Рендеринг осциллограммы и титров через FFmpeg...")

filter_complex = (
    "[0:a]showwaves=s=1280x720:mode=cline:colors=0x00f0ff|0x00a8ff:scale=sqrt,"
    "format=yuv420p,"
    "drawtext=text='RADIO 102 FM':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=100,"
    "drawtext=text='432 Hz NATURAL HARMONIC BROADCAST':fontcolor=0x38bdf8:fontsize=28:x=(w-text_w)/2:y=160,"
    "drawtext=text='PURE SOUND // NO VAVILON DISTORTIONS':fontcolor=0xa7f3d0:fontsize=32:x=(w-text_w)/2:y=h-150:enable='between(t,0,5)',"
    "drawtext=text='A18 SOVEREIGN NETWORK // KOSTANAY NODE':fontcolor=0xfecaca:fontsize=32:x=(w-text_w)/2:y=h-150:enable='gt(t,5)'[v]"
)

cmd = [
    "ffmpeg", "-y",
    "-i", str(AUDIO_RAW),
    "-filter_complex", filter_complex,
    "-map", "[v]",
    "-map", "0:a",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "22",
    "-c:a", "aac",
    "-b:a", "192k",
    "-pix_fmt", "yuv420p",
    "-shortest",
    str(FINAL_PROMO)
]

subprocess.run(cmd, check=True)
print(f"\n✅ Промо-ролик успешно создан: {FINAL_PROMO}")
print(f"📊 Размер файла: {FINAL_PROMO.stat().st_size / 1024:.1f} KB")
