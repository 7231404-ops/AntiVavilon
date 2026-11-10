import os, sys, glob, json, struct, subprocess, uuid, urllib.request, urllib.error

WORKDIR = os.path.expanduser("~/AntiVavilon")
CONFIG_PATH = os.path.expanduser("~/.tg_config")
OUT_VIDEO = os.path.join(WORKDIR, "shorts_iron_link.mp4")

FPS = 30
START_TIME = "00:00:48"
DURATION = 18.0

def log(msg):
    print(msg, flush=True)

def find_source_video():
    # Поиск исходника 1000207422.mp4 в каталоге проекта и системных папках
    search_dirs = [
        WORKDIR,
        os.path.expanduser("~/storage/downloads"),
        os.path.expanduser("~/storage/dcim/Telegram"),
        os.path.expanduser("~/storage/shared/Download")
    ]
    for d in search_dirs:
        match = glob.glob(os.path.join(d, "*1000207422*.mp4"))
        if match:
            return match[0]
    
    local = glob.glob(os.path.join(WORKDIR, "*.mp4"))
    for l in local:
        if "shorts" not in os.path.basename(l):
            return l
    return None

def get_current_gateway():
    log_file = os.path.join(WORKDIR, "tunnel.log")
    if os.path.exists(log_file):
        try:
            with open(log_file, "r", encoding="utf-8") as f:
                for line in reversed(f.readlines()):
                    if "lhr.life" in line:
                        for part in line.split():
                            if "https://" in part and "lhr.life" in part:
                                return part.strip()
        except Exception:
            pass
    return None

def extract_assets(source_video):
    poster_path = os.path.join(WORKDIR, "cover_anthem.png")
    audio_path = os.path.join(WORKDIR, "chorus_anthem.wav")
    
    log(f"[*] 1/4. Извлечение обложки и фрагмента припева ({START_TIME}, {DURATION} с)...")
    
    # 1. Снимаем стоп-кадр обложки
    cmd_pic = [
        "ffmpeg", "-y", "-ss", "00:00:05", "-i", source_video,
        "-vframes", "1", "-q:v", "2", poster_path
    ]
    subprocess.run(cmd_pic, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # 2. Вырезаем отрезок припева с плавным затуханием (fade out)
    cmd_aud = [
        "ffmpeg", "-y", "-ss", START_TIME, "-i", source_video,
        "-t", str(DURATION),
        "-af", f"afade=t=out:st={DURATION - 1.5:.2f}:d=1.5",
        audio_path
    ]
    subprocess.run(cmd_aud, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    if os.path.exists(poster_path) and os.path.exists(audio_path):
        return poster_path, audio_path
    return None, None

def render_shorts(poster, audio):
    total_frames = int(DURATION * FPS)
    log(f"[*] 2/4. Рендеринг вертикального Shorts 1080x1920 ({total_frames} кадров)...")
    
    vg = (
        "[0:v]split=2[v_bg_raw][v_fg_raw];"
        "[v_bg_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[v_blurred];"
        "[v_fg_raw]scale=1080:-1[v_fg];"
        "[v_blurred][v_fg]overlay=(W-w)/2:(H-h)/2[vbg]"
    )
    au = "[1:a]asplit=2[a_vis][a_final]"
    wv = f"[a_vis]showwaves=s=1080x280:mode=p2p:colors=0x00ffcc@0.9:scale=cbrt:r={FPS}[wave]"
    ov = "[vbg][wave]overlay=x=0:y=1560:format=auto[vout]"
    fc = f"{vg};{au};{wv};{ov}"

    cmd = [
        "ffmpeg", "-y", "-nostdin", "-hide_banner",
        "-loglevel", "warning", "-stats",
        "-loop", "1", "-framerate", str(FPS), "-i", poster,
        "-i", audio,
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "[a_final]",
        "-t", str(DURATION),
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        OUT_VIDEO
    ]
    
    ret = subprocess.run(cmd)
    return ret.returncode == 0 and os.path.exists(OUT_VIDEO)

def verify_mp4(path):
    log("[*] 3/4. Проверка структуры контейнера...")
    atoms = []
    with open(path, "rb") as f:
        size = os.path.getsize(path)
        offset = 0
        while offset < size:
            f.seek(offset)
            hdr = f.read(8)
            if len(hdr) < 8:
                break
            length, name = struct.unpack(">I4s", hdr)
            atoms.append(name.decode("latin1", "replace"))
            if length == 0:
                break
            if length == 1:
                f.seek(offset + 8)
                length = struct.unpack(">Q", f.read(8))[0]
            offset += length
            
    log(f"    структура: {' -> '.join(atoms)}")
    log(f"    размер: {os.path.getsize(path) / 1048576:.2f} МиБ")
    return "moov" in atoms

def send_to_telegram():
    token, chat_id = None, None
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("TG_BOT_TOKEN="):
                    token = line.strip().split("=", 1)[1].strip("\"'")
                elif line.startswith("TG_CHAT_ID="):
                    chat_id = line.strip().split("=", 1)[1].strip("\"'")

    if not token or not chat_id or "ВАШ_" in token:
        log("[!] Проверьте ~/.tg_config")
        return False

    gateway = get_current_gateway()
    gw_line = f"• Шлюз эфира: {gateway}\n" if gateway else ""
    
    caption = (
        "⚡️ РЕЛИЗ: ГИМН «ЖЕЛЕЗНАЯ СВЯЗЬ»\n\n"
        "• Трэк: ЦУП Теремок & Радио-102\n"
        "• Локация: Костанай / Железорудная\n"
        "• Контур: Давыдов Сергей Петрович\n"
        f"{gw_line}\n"
        "📻 В жилах железа течёт река!"
    )

    boundary = uuid.uuid4().hex
    body = bytearray()

    def add_field(name, value):
        body.extend((f"--{boundary}\r\n"
                     f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                     f"{value}\r\n").encode("utf-8"))

    add_field("chat_id", chat_id)
    add_field("caption", caption)
    add_field("supports_streaming", "true")

    body.extend((f"--{boundary}\r\n"
                 f'Content-Disposition: form-data; name="video"; filename="shorts_iron_link.mp4"\r\n'
                 f"Content-Type: video/mp4\r\n\r\n").encode("utf-8"))
    with open(OUT_VIDEO, "rb") as f:
        body.extend(f.read())
    body.extend((f"\r\n--{boundary}--\r\n").encode("utf-8"))

    url = f"https://api.telegram.org/bot{token}/sendVideo"
    req = urllib.request.Request(url, data=bytes(body))
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")

    log("[*] 4/4. Доставка в Telegram...")
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            res = resp.read().decode("utf-8", "replace")
            if '"ok":true' in res:
                log("[OK] Релизный ролик успешно доставлен в Telegram!")
                return True
            log(f"[!] Ответ API: {res[:300]}")
    except Exception as e:
        log(f"[!] Ошибка отправки: {e}")
    return False

def main():
    src = find_source_video()
    if not src:
        log("[!] Исходное видео 1000207422.mp4 не найдено. Скопируйте его в ~/AntiVavilon/")
        sys.exit(1)

    log(f"[*] Найден исходник: {src}")
    poster, audio = extract_assets(src)
    if not poster or not audio:
        log("[!] Не удалось извлечь ассеты.")
        sys.exit(1)

    if not render_shorts(poster, audio):
        log("[!] Ошибка сборки видео.")
        sys.exit(1)

    if not verify_mp4(OUT_VIDEO):
        log("[!] Контейнер повреждён.")
        sys.exit(1)

    send_to_telegram()

if __name__ == "__main__":
    main()
