#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
MEDIA = BASE / "media"
OUT_VIDEO = MEDIA / "radio102_full_promo_432hz.mp4"

# Подбираем аудиодорожку достаточной длины (гитара или степной эмбиент)
audio_src = MEDIA / "music" / "covers" / "cover_acoustic_guitar.mp3"
if not audio_src.exists():
    audio_src = MEDIA / "music" / "track_steppe_ambient_1.mp3"

print(f"[*] Сборка честного 45-секундного видео из: {audio_src.name}")

# Вертикальный холст: 1080x1920, 25 fps, ровно 45 секунд (1125 кадров)
vf_filter = (
    "color=c=0x0a0c10:s=1080x1920:r=25:d=45[bg];"
    "[1:a]showwaves=s=920x360:mode=cline:colors=0xe2a855@0.85:scale=cbrt:r=25[waves];"
    "[bg][waves]overlay=x=(W-w)/2:y=(H-h)/2[v1];"
    "[v1]drawtext=text='РАДИО - 102':fontcolor=0xf3e8d2:fontsize=76:x=(w-text_w)/2:y=420,"
    "drawtext=text='УЗЕЛ ТЧ-20 • КОСТАНАЙ':fontcolor=0x9ba1a6:fontsize=38:x=(w-text_w)/2:y=520,"
    "drawtext=text='ЛАМПОВЫЙ СТРОЙ 432 ГЦ':fontcolor=0xe2a855:fontsize=46:x=(w-text_w)/2:y=1340,"
    "drawtext=text='ВЕЩАНИЕ БЕЗ ЦИФРОВОГО ШУМА':fontcolor=0x838c95:fontsize=34:x=(w-text_w)/2:y=1420,"
    "drawtext=text='102.0 FM / ONLINE :8088':fontcolor=0x48c78e:fontsize=38:x=(w-text_w)/2:y=1510[v_out]"
)

# Зацикливание при необходимости (aloop) + срез ровно на 45 сек + строй 432 Гц
af_filter = (
    "aloop=loop=-1:size=2e+09,"
    "atrim=duration=45,"
    "asetrate=44100*432/440,aresample=44100,"
    "lowpass=f=14000,"
    "afade=t=in:st=0:d=2.5,afade=t=out:st=41.5:d=3.5,"
    "loudnorm=I=-14:LRA=7:tp=-1.5[a_out]"
)

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x0a0c10:s=1080x1920:r=25:d=45",
    "-i", str(audio_src),
    "-filter_complex", f"{vf_filter};{af_filter}",
    "-map", "[v_out]",
    "-map", "[a_out]",
    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k",
    "-t", "45",
    str(OUT_VIDEO)
]

res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
if res.returncode == 0:
    print(f"[OK] Готово! Хронометраж: ровно 45 сек. Размер: {OUT_VIDEO.stat().st_size // 1024} КБ")
else:
    print(f"[ERR] {res.stderr[-300:]}")
