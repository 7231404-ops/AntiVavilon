#!/usr/bin/env python3
import os, re, json, subprocess, time
from pathlib import Path
from datetime import datetime
import urllib.request

try:
    import requests
    USE_REQUESTS = True
except ImportError:
    USE_REQUESTS = False

BASE = Path(__file__).resolve().parent.parent
AUDIO_MP3 = BASE / "content" / "audio" / "03_radio_client_ru.mp3"
RADIO_MP3 = BASE / "content" / "radio" / "03_radio_client_ru.mp3"
LOG_FILE = BASE / "logs" / "radio_analysis.log"
TOKEN_FILE = BASE / "data" / "bot_token.txt"
CHAT_ID = "1853566764"


def sh(cmd, timeout=300):
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, text=True, timeout=timeout)
    except subprocess.CalledProcessError as e:
        return e.output or str(e)
    except subprocess.TimeoutExpired:
        return "[timeout]"


def send_tg(text, retries=3, delay=5):
    if not TOKEN_FILE.exists():
        return False
    token = TOKEN_FILE.read_text().strip()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}

    if USE_REQUESTS:
        for attempt in range(1, retries + 1):
            try:
                r = requests.post(url, json=payload, timeout=20)
                if r.status_code == 200:
                    return True
                print(f"[!] TG attempt {attempt}/{retries}: HTTP {r.status_code}")
            except Exception as e:
                print(f"[!] TG attempt {attempt}/{retries}: {e}")
            if attempt < retries:
                time.sleep(delay)
    else:
        data = json.dumps(payload).encode()
        for attempt in range(1, retries + 1):
            try:
                req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=20) as resp:
                    if resp.status == 200:
                        return True
            except Exception as e:
                print(f"[!] TG attempt {attempt}/{retries}: {e}")
            if attempt < retries:
                time.sleep(delay)
    return False


def analyze():
    report = []
    warnings = []

    if not AUDIO_MP3.exists():
        return "❌ Файл эфира не найден: " + str(AUDIO_MP3), ["файл отсутствует"]

    size_kb = AUDIO_MP3.stat().st_size // 1024
    if size_kb < 500:
        warnings.append(f"файл подозрительно маленький: {size_kb} КБ")

    probe = sh(f'ffprobe -v error -show_entries format=duration,bit_rate:stream=codec_name,sample_rate,channels -of json "{AUDIO_MP3}"')
    try:
        info = json.loads(probe)
        duration = float(info["format"]["duration"])
        bitrate = int(info["format"].get("bit_rate", 0))
        stream = info["streams"][0]
        codec = stream["codec_name"]
        sr = int(stream["sample_rate"])
        ch = int(stream["channels"])
    except Exception as e:
        return f"❌ Не удалось прочитать метаданные: {e}", ["ffprobe error"]

    mins, secs = int(duration // 60), int(duration % 60)
    report.append(f"📊 <b>Анализ эфира</b> — {datetime.now().strftime('%d.%m %H:%M')}")
    report.append(f"📁 Размер: <b>{size_kb} КБ</b>")
    report.append(f"⏱ Длительность: <b>{mins}:{secs:02d}</b>")
    report.append(f"🎚 Битрейт: {bitrate // 1000} kbps")
    report.append(f"🔧 Кодек: {codec}, {sr} Hz, {ch} ch")

    if bitrate < 96000: warnings.append(f"низкий битрейт: {bitrate // 1000} kbps")
    if sr != 44100: warnings.append(f"нестандартная частота: {sr} Hz")
    if ch != 2: warnings.append(f"не стерео: {ch} канал(а)")
    if duration < 120: warnings.append(f"эфир короче 2 минут: {mins}:{secs:02d}")
    if duration > 3600: warnings.append(f"эфир длиннее часа: {mins}:{secs:02d}")

    # Замер громкости в 1 поток
    vol = sh(f'nice -n 15 ffmpeg -nostats -threads 1 -i "{AUDIO_MP3}" -af "volumedetect" -f null - 2>&1')
    time.sleep(1)
    mean_m = re.search(r'mean_volume:\s*([-\d.]+)', vol)
    max_m = re.search(r'max_volume:\s*([-\d.]+)', vol)
    if mean_m and max_m:
        mean_v, max_v = float(mean_m.group(1)), float(max_m.group(1))
        report.append(f"🔊 Средняя громкость: {mean_v} dB")
        report.append(f"📢 Пиковая: {max_v} dB")
        if mean_v < -30: warnings.append(f"слишком тихо: средняя {mean_v} dB")
        if mean_v > -8:  warnings.append(f"слишком громко: средняя {mean_v} dB")
        if max_v > -0.5: warnings.append(f"клиппинг: пик {max_v} dB")

    # Поиск провалов тишины в 1 поток
    sil = sh(f'nice -n 15 ffmpeg -nostats -threads 1 -i "{AUDIO_MP3}" -af "silencedetect=noise=-40dB:d=3.0" -f null - 2>&1')
    sil_starts = re.findall(r'silence_start:\s*([\d.]+)', sil)
    if sil_starts:
        positions = ", ".join(f"{float(s):.0f}с" for s in sil_starts[:5])
        warnings.append(f"найдено {len(sil_starts)} провалов тишины >3.0 сек ({positions})")
        report.append(f"🔇 Провалов тишины: {len(sil_starts)}")
    else:
        report.append("🔇 Провалов тишины: нет")

    if RADIO_MP3.exists() and RADIO_MP3.resolve() == AUDIO_MP3.resolve():
        report.append("🔗 Симлинк: ОК")
    else:
        warnings.append("симлинк не указывает на 03_radio_client_ru.mp3")

    if warnings:
        report.append("\n⚠️ <b>Замечания:</b>")
        for w in warnings:
            report.append(f"• {w}")
    else:
        report.append("\n✅ <b>Эфир в норме</b>")

    return "\n".join(report), warnings


if __name__ == "__main__":
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    report, warnings = analyze()
    print(re.sub(r'<[^>]+>', '', report))
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n=== {datetime.now().isoformat()} ===\n{report}\n")
    
    # Помещаем отчет в локальную очередь Action Web
    try:
        from tg_queue import push_message, flush_queue
        push_message(report)
        sent = flush_queue()
        print(f"[{'✓' if sent > 0 else '•'}] Отчёт {'отправлен в TG' if sent > 0 else 'помещен в автономную очередь'}")
    except Exception as e:
        print(f"[!] Очередь TG: {e}")
