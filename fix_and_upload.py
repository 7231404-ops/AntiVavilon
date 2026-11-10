import os, sys, glob, struct, subprocess, uuid, urllib.request, urllib.error

WORKDIR = os.path.expanduser("~/AntiVavilon")
OUT_VIDEO = os.path.join(WORKDIR, "shorts_a18_bard_fixed.mp4")
CONFIG_PATH = os.path.expanduser("~/.tg_config")
AUDIO_FILE = os.path.join(WORKDIR, "song_beat.wav")

if not os.path.exists(AUDIO_FILE):
    AUDIO_FILE = os.path.join(WORKDIR, "song.wav")
if not os.path.exists(AUDIO_FILE):
    AUDIO_FILE = os.path.join(WORKDIR, "track_instrumental.wav")

FPS = 30

def log(msg):
    print(msg, flush=True)

def pick_poster():
    candidates = ["frame.png", "poster.png", "poster.jpg"]
    for c in candidates:
        p = os.path.join(WORKDIR, c)
        if os.path.exists(p):
            return p
    raw = glob.glob(os.path.join(WORKDIR, "*.png")) + glob.glob(os.path.join(WORKDIR, "*.jpg"))
    valid = [p for p in raw if not os.path.basename(p).startswith(("shorts", "promo"))]
    return valid[0] if valid else None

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
    return "https://a854d78371c493.lhr.life"

def get_audio_duration(path):
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)
    try:
        dur = float(res.stdout.strip())
        return min(dur, 15.0)
    except Exception:
        return 6.30

def build_video(poster, audio):
    duration = get_audio_duration(audio)
    total_frames = int(duration * FPS)
    log(f"[*] 1/3. Рендеринг видеоряда на живом аудио: {os.path.basename(audio)} ({duration:.2f} сек, {total_frames} кадров)...")

    vg = (
        "[0:v]split=2[v_bg_raw][v_fg_raw];"
        "[v_bg_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[v_blurred];"
        "[v_fg_raw]scale=1080:-1[v_fg];"
        "[v_blurred][v_fg]overlay=(W-w)/2:(H-h)/2[vbg]"
    )
    au = f"[1:a]volume=1.0,afade=t=out:st={max(0, duration-1.0)}:d=1.0,asplit=2[a_vis][a_final]"
    wv = f"[a_vis]showwaves=s=1080x280:mode=p2p:colors=0xffd700@0.85:scale=cbrt:r={FPS}[wave]"
    ov = "[vbg][wave]overlay=x=0:y=1560:format=auto[vout]"
    fc = f"{vg};{au};{wv};{ov}"

    cmd = [
        "ffmpeg", "-y", "-nostdin", "-hide_banner",
        "-loglevel", "warning", "-stats",
        "-loop", "1", "-framerate", str(FPS), "-i", poster,
        "-i", audio,
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "[a_final]",
        "-t", str(duration),
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        OUT_VIDEO
    ]

    ret = subprocess.run(cmd)
    return ret.returncode == 0 and os.path.exists(OUT_VIDEO)

def top_level_atoms(path):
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
    return atoms

def verify_video(path):
    log("[*] 2/3. Проверка контейнера...")
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=nb_read_frames,duration", "-of", "csv=p=0", path]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, text=True).stdout.strip().split(",")
    frames = res[0] if len(res) > 0 else "?"
    dur = res[1] if len(res) > 1 else "?"
    
    atoms = top_level_atoms(path)
    log(f"    длительность: {dur} сек, кадров: {frames}")
    log(f"    структура: {' -> '.join(atoms)}")
    log(f"    размер: {os.path.getsize(path) / 1048576:.2f} МиБ")
    return "moov" in atoms

def send_video(token, chat_id):
    gateway_url = get_current_gateway()
    caption = (
        "⚡️ БОЕВОЙ SHORTS: РАДИО-102 & ЦУП ТЕРЕМОК\n\n"
        "• Живой бит: song_beat [A18 Core]\n"
        "• Формат: 9:16 Adaptive Canvas\n"
        "• Вектор: 0 + 0 = 1\n"
        f"• Шлюз эфира: {gateway_url}\n\n"
        "📻 Контур Давыдова в действии."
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
                 f'Content-Disposition: form-data; name="video"; filename="shorts_bard_fixed.mp4"\r\n'
                 f"Content-Type: video/mp4\r\n\r\n").encode("utf-8"))
    with open(OUT_VIDEO, "rb") as f:
        body.extend(f.read())
    body.extend((f"\r\n--{boundary}--\r\n").encode("utf-8"))

    url = f"https://api.telegram.org/bot{token}/sendVideo"
    req = urllib.request.Request(url, data=bytes(body))
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")

    log("[*] 3/3. Отправка в Telegram API...")
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            result = resp.read().decode("utf-8", "replace")
            if '"ok":true' in result:
                log("[OK] Полный ролик с живым битом успешно доставлен в Telegram!")
                return True
            log(f"[!] Ответ API: {result[:300]}")
    except Exception as e:
        log(f"[!] Сетевой сбой: {e}")
    return False

def main():
    poster = pick_poster()
    if not poster:
        log(f"[!] Постер не найден в {WORKDIR}")
        sys.exit(1)

    if not build_video(poster, AUDIO_FILE):
        log("[!] Сбой сборки видео.")
        sys.exit(1)

    if not verify_video(OUT_VIDEO):
        log("[!] Ошибка проверки файла.")
        sys.exit(1)

    token, chat_id = None, None
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("TG_BOT_TOKEN="):
                    token = line.strip().split("=", 1)[1].strip("\"'")
                elif line.startswith("TG_CHAT_ID="):
                    chat_id = line.strip().split("=", 1)[1].strip("\"'")

    if not token or not chat_id or "ВАШ_" in token:
        log("[!] Проверьте TG_BOT_TOKEN и TG_CHAT_ID в ~/.tg_config")
        sys.exit(1)

    send_video(token, chat_id)

if __name__ == "__main__":
    main()
