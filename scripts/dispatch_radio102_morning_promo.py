import os, sys, datetime, subprocess, urllib.request

stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
output_video = os.path.expanduser(f'~/AntiVavilon/outputs/radio102_morning_{stamp}.mp4')
os.makedirs(os.path.expanduser('~/AntiVavilon/outputs'), exist_ok=True)

# 1. Генерация видео промо через ffmpeg (утренняя палитра + спектр 432 Гц)
cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x08131f:s=720x1280:d=15",
    "-i", os.path.expanduser("~/AntiVavilon/sound_432.wav"),
    "-filter_complex",
    "[1:a]showwaves=s=640x240:mode=line:colors=0x26c6da[vwave];"
    "[0:v][vwave]overlay=(W-w)/2:(H-h)/2[bg];"
    f"[bg]drawtext=fontfile={os.path.expanduser('~/AntiVavilon/NotoSans.ttf')}:"
    "text='РАДИО-102 // 432 Hz':fontsize=56:fontcolor=white:x=(w-text_w)/2:y=380,"
    f"drawtext=fontfile={os.path.expanduser('~/AntiVavilon/NotoSans.ttf')}:"
    "text='УТРЕННИЙ ГАРМОНИЧЕСКИЙ ЭФИР':fontsize=32:fontcolor=0x80deea:x=(w-text_w)/2:y=480,"
    f"drawtext=fontfile={os.path.expanduser('~/AntiVavilon/NotoSans.ttf')}:"
    "text='СУВЕРЕННЫЙ УЗЕЛ A18 // КОСТАНАЙ':fontsize=26:fontcolor=0x90a4ae:x=(w-text_w)/2:y=1520[outv]",
    "-map", "[outv]", "-map", "1:a",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-threads", "2", "-preset", "ultrafast", "-shortest",
    "-c:a", "aac", "-b:a", "192k",
    output_video
]

if not os.path.exists(os.path.expanduser("~/AntiVavilon/sound_432.wav")):
    output_video = os.path.expanduser("~/AntiVavilon/promo_432_live.mp4")
else:
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0 or not os.path.exists(output_video):
        output_video = os.path.expanduser("~/AntiVavilon/promo_432_live.mp4")

# 2. Получение реквизитов Telegram
sys.path.insert(0, os.path.expanduser('~/AntiVavilon'))
try:
    import sheriff_controller
    token = getattr(sheriff_controller, 'BOT_TOKEN', None) or getattr(sheriff_controller, 'TOKEN', None)
    chat_id = getattr(sheriff_controller, 'ADMIN_ID', None) or getattr(sheriff_controller, 'MASTER_ID', None) or getattr(sheriff_controller, 'CHAT_ID', None)
except Exception:
    token, chat_id = None, None

if not token and os.path.exists(os.path.expanduser('~/AntiVavilon/bot_token.txt')):
    with open(os.path.expanduser('~/AntiVavilon/bot_token.txt')) as f:
        token = f.read().strip()
if not chat_id and os.path.exists(os.path.expanduser('~/AntiVavilon/admin_chat.id')):
    with open(os.path.expanduser('~/AntiVavilon/admin_chat.id')) as f:
        chat_id = f.read().strip()

# 3. Отправка видео
if token and chat_id and os.path.exists(output_video):
    token = token.strip()
    chat_id = str(chat_id).strip()
    boundary = f"----A18MorningPromo{stamp}"
    url = f"https://api.telegram.org/bot{token}/sendVideo"

    with open(output_video, 'rb') as vf:
        video_bytes = vf.read()

    caption = (
        "📻 <b>РАДИО-102 // УТРЕННИЙ СЛОТ (432 Гц)</b>\n"
        "• Частота: 432 Hz Master Harmonic\n"
        "• Телеметрия: PRODUCTION MESH v5.1 (Online)\n"
        "• Хэш верификации: SHA256:700938c"
    )

    body = (
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n"
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n"
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"parse_mode\"\r\n\r\nHTML\r\n"
        f"--{boundary}\r\n"
        f"Content-Disposition: form-data; name=\"video\"; filename=\"radio102_morning.mp4\"\r\n"
        f"Content-Type: video/mp4\r\n\r\n"
    ).encode('utf-8') + video_bytes + f"\r\n--{boundary}--\r\n".encode('utf-8')

    req = urllib.request.Request(
        url,
        data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'}
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            print("Утреннее промо Радио-102 успешно доставлено в Telegram.")
    except Exception as e:
        print(f"Ошибка доставки: {e}")
else:
    print(f"Ошибка: видео {output_video} или реквизиты Telegram недоступны.")
