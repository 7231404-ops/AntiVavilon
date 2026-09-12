from render_visual import render_visual
#!/usr/bin/env python3
import os, sys, json, subprocess, argparse, tempfile, shutil
import numpy as np
import requests

TELEGRAM_TOKEN = "***REMOVED_A18_OLD_1***"
TELEGRAM_CHAT_ID = "1853566764"
TARGET_LUFS = -12.0
LUFS_TOLERANCE = 2.5
TRUE_PEAK_LIMIT = -1.0
BPM_MIN, BPM_MAX = 122, 126   # временно для теста
MIN_TRACK_DURATION = 180
CROSSFADE_BEATS = 8
VISUAL_BG = "background.jpg"

def send_telegram(text):
    if TELEGRAM_CHAT_ID == "1853566764":
        print("[WARN] Chat ID не указан.")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"}, timeout=10)
    except Exception as e:
        print(f"[ERROR] Telegram: {e}")

def detect_bpm(samples, sr):
    frame_size = int(sr * 0.01)
    if len(samples) < frame_size:
        return 120.0
    frames = np.array([samples[i:i+frame_size] for i in range(0, len(samples)-frame_size, frame_size)])
    rms = np.sqrt(np.mean(frames**2, axis=1))
    threshold = np.mean(rms) + 0.5 * np.std(rms)
    peaks = (rms > threshold).astype(int)
    edges = np.diff(peaks, prepend=0)
    beat_times = np.where(edges == 1)[0] * 0.01
    if len(beat_times) >= 2:
        intervals = np.diff(beat_times)
        avg_interval = np.mean(intervals)
        bpm = 60.0 / avg_interval if avg_interval > 0 else 120.0
    else:
        bpm = 120.0
    return float(bpm)

def get_duration_ffprobe(filepath):
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "json", filepath
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    data = json.loads(res.stdout)
    return float(data["format"]["duration"])

def analyze_track(filepath):
    duration = get_duration_ffprobe(filepath)
    # Загрузка аудио
    cmd_read = [
        "ffmpeg", "-i", filepath,
        "-f", "f64le",
        "-acodec", "pcm_f64le",
        "-ac", "1",
        "-ar", "44100",
        "-"
    ]
    proc = subprocess.run(cmd_read, capture_output=True)
    samples = np.frombuffer(proc.stdout, dtype=np.float64)
    if len(samples) == 0:
        raise RuntimeError("Не удалось загрузить аудио")
    sr = 44100
    bpm = detect_bpm(samples, sr)
    # LUFS через ffmpeg
    cmd_loud = [
        "ffmpeg", "-i", filepath,
        "-af", "loudnorm=I=-12:TP=-1:print_format=json",
        "-f", "null", "/dev/null"
    ]
    res_loud = subprocess.run(cmd_loud, capture_output=True, text=True)
    output = res_loud.stderr
    # Надёжный поиск JSON-объекта (с балансом скобок)
    start = output.find('{')
    if start == -1:
        raise RuntimeError("JSON не найден в выводе loudnorm")
    balance = 0
    end = start
    for i in range(start, len(output)):
        if output[i] == '{':
            balance += 1
        elif output[i] == '}':
            balance -= 1
            if balance == 0:
                end = i
                break
    json_str = output[start:end+1]
    loudness_data = json.loads(json_str)
    input_lufs = float(loudness_data["input_i"])
    input_tp = float(loudness_data["input_tp"])
    # Тишина
    threshold = 10**(-60/20)
    above_thresh = np.abs(samples) > threshold
    if np.any(above_thresh):
        start_silence_frames = np.argmax(above_thresh)
    else:
        start_silence_frames = len(samples)
    start_silence_ms = (start_silence_frames / sr) * 1000
    reversed_above = np.abs(samples[::-1]) > threshold
    if np.any(reversed_above):
        end_silence_frames = np.argmax(reversed_above)
    else:
        end_silence_frames = len(samples)
    end_silence_ms = (end_silence_frames / sr) * 1000
    outro_std = np.std(samples[-2*sr:]) if len(samples) > 2*sr else 0.0
    return {
        "file": os.path.basename(filepath),
        "duration_sec": round(duration, 2),
        "bpm": round(bpm, 1),
        "loudness_lufs": round(input_lufs, 1),
        "true_peak_db": round(input_tp, 2),
        "start_silence_ms": round(start_silence_ms, 2),
        "end_silence_ms": round(end_silence_ms, 2),
        "outro_energy_std": round(float(outro_std), 4),
    }

def run_qc(tracks):
    faults = []
    for t in tracks:
        if not (TARGET_LUFS - LUFS_TOLERANCE <= t['loudness_lufs'] <= TARGET_LUFS + LUFS_TOLERANCE):
            faults.append(f"{t['file']}: LUFS {t['loudness_lufs']} вне допуска")
        if t['true_peak_db'] > TRUE_PEAK_LIMIT:
            faults.append(f"{t['file']}: True Peak {t['true_peak_db']} превышает -1 dBTP")
        if t['duration_sec'] < MIN_TRACK_DURATION:
            faults.append(f"{t['file']}: слишком короткий ({t['duration_sec']}с)")
        if not (BPM_MIN <= t['bpm'] <= BPM_MAX):
            faults.append(f"{t['file']}: BPM {t['bpm']} вне стиля")
    rights_ok = os.path.exists("rights.yaml")
    passed = (len(faults) == 0) and rights_ok
    return passed, faults

def build_mix(track_files, output_mix):
    if len(track_files) < 2:
        shutil.copy(track_files[0], output_mix)
        return
    cross_dur = (CROSSFADE_BEATS * 60) / 124.0
    inputs = []
    filter_parts = []
    for idx, f in enumerate(track_files):
        inputs.extend(["-i", f])
        filter_parts.append(f"[{idx}:a]")
    filter_complex = f"{filter_parts[0]}{filter_parts[1]}acrossfade=d={cross_dur}:c1=tri:c2=tri[a1]"
    last_label = "a1"
    for j in range(2, len(track_files)):
        next_label = f"a{j}"
        filter_complex += f"; [{last_label}]{filter_parts[j]}acrossfade=d={cross_dur}:c1=tri:c2=tri[{next_label}]"
        last_label = next_label
    cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", filter_complex, "-map", f"[{last_label}]", "-c:a", "pcm_s24le", output_mix]
    print("[CMD]", " ".join(cmd))
    subprocess.run(cmd, check=True)

def render_video(audio_path, output_video):
    if not os.path.exists(VISUAL_BG):
        print(f"[WARN] {VISUAL_BG} не найден.")
        return
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", VISUAL_BG,
        "-i", audio_path,
        "-c:v", "libx264", "-tune", "stillimage", "-preset", "fast",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-pix_fmt", "yuv420p",
        output_video
    ]
    print("[CMD]", " ".join(cmd))
    subprocess.run(cmd, check=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_dir", required=True)
    parser.add_argument("--output_mix", default="step_flow_mix.wav")
    parser.add_argument("--output_video", default="step_flow_mix.mp4")
    args = parser.parse_args()
    tracks = []
    for fname in sorted(os.listdir(args.input_dir)):
        if fname.lower().endswith(".wav"):
            full = os.path.join(args.input_dir, fname)
            tracks.append(analyze_track(full))
    if not tracks:
        print("❌ Нет WAV-файлов")
        sys.exit(1)
    with open("tracks_analysis.json", "w") as f:
        json.dump(tracks, f, indent=2)
    print("✅ Анализ сохранён")
    passed, faults = run_qc(tracks)
    status = "✅ PASSED" if passed else "❌ FAILED"
    msg = f"🎛 *MUSIC FACTORY QC* [{status}]\n"
    if faults:
        msg += "*Несоответствия:*\n" + "\n".join(f"• {f}" for f in faults)
    else:
        msg += "Все треки соответствуют стандарту\n✅ Права подтверждены\nЗапускаю сборку..."
    print(msg)
    send_telegram(msg)
    if not passed:
        print("⛔ Сборка остановлена.")
        sys.exit(1)
    track_paths = [os.path.join(args.input_dir, t["file"]) for t in tracks]
    build_mix(track_paths, args.output_mix)
    print(f"🎧 Микс: {args.output_mix}")
    render_visual(args.output_mix, args.output_video, VISUAL_BG)
    print(f"🎬 Видео: {args.output_video}")
    final_msg = (
        f"🏁 *STEPPE FLOW 001 готов!*\n"
        f"Длительность: {sum(t['duration_sec'] for t in tracks)//60} мин\n"
        f"Треков: {len(tracks)}\n"
        f"Статус: {status}\n"
        f"Микс: {args.output_mix}\n"
        f"Видео: {args.output_video}"
    )
    keyboard = {
        "inline_keyboard": [
            [
                {"text": "✅ Утвердить", "callback_data": f"approve_{args.output_mix}"},
                {"text": "❌ Отклонить", "callback_data": f"reject_{args.output_mix}"}
            ],
            [
                {"text": "🎧 Слушать фрагмент", "callback_data": f"preview_{args.output_mix}"}
            ]
        ]
    }
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
                  json={"chat_id": TELEGRAM_CHAT_ID, "text": final_msg, "reply_markup": keyboard, "parse_mode": "Markdown"})
    print(final_msg)

if __name__ == "__main__":
    main()
