import os, sys, glob

# Поиск любого постера в папке
posters = glob.glob("*.png") + glob.glob("*.jpg")
posters = [p for p in posters if not p.startswith("shorts") and not p.startswith("promo")]

if not posters:
    print("[!] Положи хотя бы одно изображение (постер Барда, Теремка или А18) в ~/AntiVavilon")
    sys.exit(1)

POSTER = posters[0]
print(f"[*] Используем визуальную основу: {POSTER}")

OUT_VIDEO = "shorts_a18_bard.mp4"
DURATION = 12

# Сборка: 
# 1. Звук: бас 108 Гц + гармоника 432 Гц
# 2. Видео: кинематографичный динамический зум постера под вертикальный формат 1080x1920
# 3. Наложение: сочная осциллограмма волны 432 Гц в нижней трети экрана
cmd = (
    f"ffmpeg -y "
    f"-loop 1 -i \"{POSTER}\" "
    f"-f lavfi -i \"sine=frequency=432:duration={DURATION}\" "
    f"-f lavfi -i \"sine=frequency=108:duration={DURATION}\" "
    f"-filter_complex \""
    f"[1:a][2:a]amix=inputs=2:weights=0.7 0.4[aout];"
    f"[aout]asplit=2[a_vis][a_final];"
    f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
    f"zoompan=z='min(zoom+0.0015,1.25)':d={DURATION}*30:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920[vbg];"
    f"[a_vis]showwaves=s=1080x320:mode=p2p:colors=0x00ffcc@0.9:scale=cbrt[wave];"
    f"[vbg][wave]overlay=x=0:y=1380:format=auto[vout]\" "
    f"-map \"[vout]\" -map \"[a_final]\" "
    f"-c:v libx264 -preset fast -pix_fmt yuv420p -r 30 "
    f"-c:a aac -b:a 192k -shortest {OUT_VIDEO}"
)

print("[*] Рендеринг кинематографичного Shorts...")
res = os.system(cmd)

if res == 0:
    print(f"[OK] Готово! Сочный ролик собран: {OUT_VIDEO}")
    # Отправка через готовый upload_to_tg.py
    os.system("python3 upload_to_tg.py")
else:
    print("[!] Ошибка FFmpeg")
