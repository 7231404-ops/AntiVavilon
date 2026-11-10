#!/usr/bin/env python3
import os
import subprocess

for env_path in ["~/AntiVavilon/config/.telegram.env", "~/AntiVavilon/.control_channel.env", "~/AntiVavilon/.env"]:
    p = os.path.expanduser(env_path)
    if os.path.exists(p):
        with open(p) as f:
            for line in f:
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.strip().split("=", 1)
                    os.environ.setdefault(k, v.strip("'\""))

OUT_MP4 = os.path.expanduser("~/AntiVavilon/ready_to_publish/crt_spirograph_432hz.mp4")
TG_CHAT_ID = os.getenv("TG_CHAT_ID", os.getenv("TELEGRAM_ADMIN_ID", "1853566764"))
TG_TOKEN = os.getenv("TG_BOT_TOKEN", "")

print("[*] Генерация гармонического спирографа 432 Гц (FFmpeg 8.x Vector CRT)...")

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "sine=frequency=432:sample_rate=48000:duration=15",
    "-f", "lavfi", "-i", "sine=frequency=3024.2:sample_rate=48000:duration=15",
    "-filter_complex",
    "[0:a][1:a]amerge=inputs=2,asplit=2[a_vis][a_out];"
    "[a_vis]avectorscope=s=1080x1920:m=lissajous:r=30:draw=line:scale=log:rc=0:gc=255:bc=120:zoom=1.2,split=2[v_base][v_blur];"
    "[v_blur]gblur=sigma=2:steps=2[glow];"
    "[v_base][glow]blend=all_mode=addition[v]",
    "-map", "[v]",
    "-map", "[a_out]",
    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k",
    OUT_MP4
]

res = subprocess.run(cmd)

if os.path.exists(OUT_MP4) and os.path.getsize(OUT_MP4) > 1000:
    size_kb = os.path.getsize(OUT_MP4) // 1024
    print(f"[+] Спирограф успешно сформирован: {OUT_MP4} ({size_kb} KB)")
    
    os.makedirs("/sdcard/Movies/AntiVavilon", exist_ok=True)
    subprocess.run(["cp", "-f", OUT_MP4, "/sdcard/Movies/AntiVavilon/"])
    print("[+] Ролик обновлен в /sdcard/Movies/AntiVavilon/")
    
    if TG_TOKEN:
        print(f"[*] Отправка в Telegram чат {TG_CHAT_ID}...")
        tg_cmd = [
            "curl", "-s", "-F", f"chat_id={TG_CHAT_ID}",
            "-F", "caption=📐 А18: Векторный спирограф ЭЛТ (432 Гц × 3024.2 Гц, k=7) | Чистый синтез 1080x1920",
            "-F", f"video=@{OUT_MP4}",
            f"https://api.telegram.org/bot{TG_TOKEN}/sendVideo"
        ]
        subprocess.run(tg_cmd)
        print("[+] Видео доставлено в канал.")
    else:
        print("[i] TG_BOT_TOKEN не задан.")
else:
    print("[-] Ошибка генерации видеофайла.")
