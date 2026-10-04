#!/usr/bin/env python3
import os
import subprocess
import wave
import struct
import math
import tempfile
from pathlib import Path

MEDIA_DIR = Path.home() / "AntiVavilon" / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = MEDIA_DIR / "a18_proof_15s.mp4"

print("🎬 Сборка инженерного промо 9:16 (15 сек, гармоника 432 Гц)...")

# 1. Генерация субтитра ASS с точной версткой (1080x1920)
ass_content = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Sans,68,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,0,2,40,40,1450,1
Style: Subtitle,Sans,36,&H00FFA658,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,1,0,2,40,40,1350,1
Style: Badge,Sans,44,&H0050B93F,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,1,0,2,40,40,1100,1
Style: Metric,Sans,34,&H00D9D1C9,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,2,40,40,750,1
Style: Foot,Sans,42,&H002299D2,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,1,0,2,40,40,350,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:15.00,Title,,0,0,0,,A18 SYSTEMS
Dialogue: 0,0:00:00.00,0:00:15.00,Subtitle,,0,0,0,,SOVEREIGN EDGE NODE \\N TCH-20 KOSTANAY
Dialogue: 0,0:00:00.00,0:00:15.00,Badge,,0,0,0,,● STAGE: TRL 6 (PRE-REVENUE)
Dialogue: 0,0:00:00.00,0:00:15.00,Metric,,0,0,0,,[✓] AIR-GAP GATEWAY: 127.0.0.1:8088\\N[✓] KNOWLEDGE REPO: 10,796 DOCS (FTS5)\\N[✓] COMPLIANCE: LAW OF RK ON DATA\\N[✓] ROUTE: CLOUDFLARE EDGE (AKX)
Dialogue: 0,0:00:00.00,0:00:15.00,Foot,,0,0,0,,OCTOBER 2026 // QOSTANAI HUB
"""

with tempfile.NamedTemporaryFile("w", suffix=".ass", delete=False) as f:
    f.write(ass_content)
    ass_path = f.name

# 2. Сборка видео через FFmpeg с визуализацией частоты 432 Гц
cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x0a0e14:s=1080x1920:d=15:r=30",
    "-f", "lavfi", "-i", "sine=frequency=432:sample_rate=44100:duration=15",
    "-filter_complex",
    f"[1:a]asplit=2[a_out][a_wave];[a_wave]showwaves=s=1080x300:mode=line:colors=0x58a6ff[wave];[0:v][wave]overlay=0:1250[bg_wave];[bg_wave]subtitles={ass_path}[v_out]",
    "-map", "[v_out]",
    "-map", "[a_out]",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "128k",
    str(OUT_MP4)
]

res = subprocess.run(cmd, capture_output=True, text=True)
os.remove(ass_path)

if res.returncode == 0 and OUT_MP4.exists():
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"✅ Видео успешно собрано: {OUT_MP4} ({size_mb:.2f} MB)")
else:
    print("⚠ Ошибка рендера:\n", res.stderr[-500:])
