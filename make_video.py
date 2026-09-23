import subprocess, os

lines = [
    "A18 SOVEREIGN CONTOUR - TCh-20 KOSTANAY",
    "Avtonomnyy kontur ucheta prostoev",
    "----------------------------------------",
    "[OK] Opros vibrodatchikov buks i reduktorov",
    "[OK] Sverka s grafikom ASU DK",
    "[OK] Verifikaciya telemetrii uzlov",
    "----------------------------------------",
    "DIAGNOSTICHESKAYA KARTA UCHASTKA:",
    "Manevrovyy TEM-2 #114  | NORMA     | +420 000 KZT",
    "Strelochnyy perevod #12 | OPTIMALNO | +150 000 KZT",
    "Tyagovyy transformator | BEZ SBOEV | +310 000 KZT",
    "Shlyuz AntiVavilon Core| SYNCED    | +180 000 KZT",
    "----------------------------------------",
    "INCIDENTY PREDOTVRASHCHYONY",
    "EKONOMICHESKIY EFFEKT: +1 060 000 KZT/smena"
]

text_file = os.path.expanduser('~/AntiVavilon/overlay.txt')
with open(text_file, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

out_mp4 = os.path.expanduser('~/AntiVavilon/tch20_demo.mp4')

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x0a0f18:s=1080x1920:d=8",
    "-vf", f"drawtext=textfile='{text_file}':fontcolor=0x00FF66:fontsize=36:line_spacing=24:x=(w-text_w)/2:y=(h-text_h)/2",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "25",
    out_mp4
]

subprocess.run(cmd, check=True)
print("SUCCESS")
