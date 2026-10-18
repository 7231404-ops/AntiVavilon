#!/usr/bin/env python3
import json
import hashlib
import subprocess
import time
from pathlib import Path

BASE_DIR = Path('/data/data/com.termux/files/home/AntiVavilon')
MEM_DIR = BASE_DIR / 'memory_of_kostanay'
STORIES_DIR = MEM_DIR / 'db' / 'stories'
AUDIO_DIR = MEM_DIR / 'audio' / 'master'
LEDGER_FILE = MEM_DIR / 'db' / 'broadcast_ledger.jsonl'

score = 100
penalties = []
checks = {}

# 1. Проверка демона runit (макс -25)
res_sv = subprocess.run(["sv", "status", "tubeteika-8088"], capture_output=True, text=True)
if res_sv.returncode == 0 and "run:" in res_sv.stdout:
    checks["Служба (runit)"] = "OK"
else:
    score -= 25
    checks["Служба (runit)"] = "FAIL"
    penalties.append("Демон вещания остановлен или сбоит (-25)")

# 2. Проверка живого стрима по HTTP (макс -20)
res_curl = subprocess.run(["curl", "-s", "-m", "2", "http://localhost:8088/stream"], capture_output=True)
if len(res_curl.stdout) > 1000:
    checks["Живой поток (HTTP/8088)"] = "OK"
else:
    score -= 20
    checks["Живой поток (HTTP/8088)"] = "FAIL"
    penalties.append("Поток /stream не отдает аудиобайты (-20)")

# 3. Целостность мастер-аудиофайлов SHA-256 (макс -20)
corrupted_audio = 0
total_audio = 0
if STORIES_DIR.exists():
    for f in STORIES_DIR.glob("*.json"):
        try:
            d = json.load(open(f, encoding='utf-8'))
            expected_h = d.get('audio', {}).get('master_sha256')
            audio_path = Path(d.get('audio', {}).get('master_file', ''))
            if expected_h and audio_path.exists():
                total_audio += 1
                with open(audio_path, 'rb') as af:
                    real_h = hashlib.sha256(af.read()).hexdigest()
                if real_h != expected_h:
                    corrupted_audio += 1
        except Exception:
            pass

if corrupted_audio == 0:
    checks["Целостность аудио (SHA-256)"] = f"OK ({total_audio} проверено)"
else:
    score -= min(20, corrupted_audio * 10)
    checks["Целостность аудио (SHA-256)"] = f"FAIL ({corrupted_audio} повреждено)"
    penalties.append(f"Несовпадение хэшей у {corrupted_audio} файлов (-{min(20, corrupted_audio * 10)})")

# 4. Свежесть последнего эфира (макс -15)
last_sec_ago = None
if LEDGER_FILE.exists() and LEDGER_FILE.stat().st_size > 0:
    with open(LEDGER_FILE, 'r', encoding='utf-8') as f:
        lines = [l.strip() for l in f if l.strip()]
        if lines:
            last_rec = json.loads(lines[-1])
            t_str = last_rec.get('timestamp')
            if t_str:
                try:
                    t_ep = time.mktime(time.strptime(t_str, "%Y-%m-%d %H:%M:%S"))
                    last_sec_ago = int(time.time() - t_ep)
                except Exception:
                    pass

if last_sec_ago is not None and last_sec_ago < 86400:
    checks["Свежесть эфира"] = f"OK ({last_sec_ago}с назад)"
else:
    score -= 15
    checks["Свежесть эфира"] = "STALE (>24ч или нет записей)"
    penalties.append("Отсутствуют свежие эфирные фиксации (-15)")

# 5. Индекс здоровья
score = max(0, score)
grade = "EXCELLENT" if score >= 90 else ("WARNING" if score >= 70 else "CRITICAL")

print("==================================================================")
print("                  АНТИВАВИЛОН // ЗДОРОВЬЕ УЗЛА                   ")
print("==================================================================")
for k, v in checks.items():
    print(f"{k:<32}: {v}")
print("------------------------------------------------------------------")
print(f"ИНДЕКС ЗДОРОВЬЯ УЗЛА (HEALTH INDEX): {score}/100 [{grade}]")
if penalties:
    print("Замечания инварианта:")
    for p in penalties:
        print(f"  [-] {p}")
else:
    print("Инварианты целостности соблюдены на 100%. Узел автономен.")
print("==================================================================")
