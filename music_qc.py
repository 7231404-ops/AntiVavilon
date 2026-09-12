#!/usr/bin/env python3
import json
import os
import requests

# ---------- НАСТРОЙКИ TELEGRAM ----------
TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "ВАШ_РЕАЛЬНЫЙ_CHAT_ID"   # <-- замените на настоящий

def send_telegram(text):
    if CHAT_ID == "ВАШ_РЕАЛЬНЫЙ_CHAT_ID":
        print("[WARN] Chat ID не указан. Отправка в Telegram пропущена.")
        return
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}, timeout=10)
    except Exception as e:
        print(f"[ERROR] Ошибка Telegram: {e}")

# ---------- ЗАГРУЗКА АНАЛИЗА ТРЕКОВ ----------
if not os.path.exists("tracks_analysis.json"):
    print("❌ Файл tracks_analysis.json не найден. Сначала запустите анализатор.")
    exit(1)

with open("tracks_analysis.json") as f:
    tracks = json.load(f)

# ---------- ЭТАЛОННЫЕ ПАРАМЕТРЫ ----------
TARGET_LUFS = -12.0
LUFS_TOLERANCE = 2.5
TRUE_PEAK_LIMIT = -1.0
BPM_MIN, BPM_MAX = 122, 126
MIN_TRACK_DURATION = 180

# ---------- QC-ПРОВЕРКА ----------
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

if not faults and rights_ok:
    status = "✅ PASSED"
else:
    status = "❌ FAILED"

msg = f"🎛 *MUSIC QC REPORT* [{status}]\n"
if faults:
    msg += "*Обнаружены несоответствия:*\n" + "\n".join(f"• {f}" for f in faults)
else:
    msg += "• Все треки соответствуют стандарту\n• Права подтверждены"
    msg += "\n\n✅ *Готов к утверждению*"

print(msg)
send_telegram(msg)
