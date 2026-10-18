import os
import sys
import glob
import json
import time
import subprocess

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LORE_DIR = os.path.join(BASE_DIR, "content", "lore")
AUDIO_DIR = os.path.join(BASE_DIR, "content", "audio")
LOG_DIR = os.path.join(BASE_DIR, "logs")

os.makedirs(LORE_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

TTS_LOG_FILE = os.path.join(LOG_DIR, "tts.log")

def log_tts_error(voice, stderr_msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(TTS_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] Voice: {voice} | Error:\n{stderr_msg}\n{'-'*40}\n")

def get_next_artifact_id():
    existing = glob.glob(os.path.join(LORE_DIR, "kst-lore-*.md"))
    max_num = 23
    for path in existing:
        fname = os.path.basename(path)
        try:
            num = int(fname.replace("kst-lore-", "").replace(".md", ""))
            if num > max_num:
                max_num = num
        except ValueError:
            pass
    return f"kst-lore-{(max_num + 1):06d}"

artifact_id = get_next_artifact_id()
md_path = os.path.join(LORE_DIR, f"{artifact_id}.md")
audio_path = os.path.join(AUDIO_DIR, f"{artifact_id}.mp3")
meta_path = os.path.join(LORE_DIR, f"{artifact_id}.json")

text_content = (
    f"Артефакт {artifact_id}. Узел Костанай. "
    "Антивавилонский контур цифрового иммунитета. "
    "Матрица инварианта: ноль плюс ноль равно единице. "
    "Славянский счет: Аз, Веди, Глаголь, Добро, Есть. "
    "Внимание сохранено, алгоритмический шум отсечен. "
    "Точка сборки зафиксирована."
)

lore_markdown = f"""---
id: {artifact_id}
date: {time.strftime('%Y-%m-%d %H:%M:%S')}
invariant: "0 + 0 = 1"
cipher: "Азъ-Вѣди-Глаголи"
node: "Kostanay HTTP/8088"
---

# {artifact_id.upper()} // АВТОНОМНЫЙ ХРОНОТОП

> **Инвариант узла:** `0 + 0 = 1`  
> **Числовой контур:** Славянская арифметика и мера Буквицы  

Внешний морок цифрового Вавилона нейтрализован. Каждый такт алгоритма направлен на монетизацию свободного внимания и суверенитет локального узла. 

## Лог фиксации
* Дата генерации: {time.strftime('%Y-%m-%d')}
* Статус ключа: Активен
* Звуковой слепок: `{artifact_id}.mp3`
"""

with open(md_path, "w", encoding="utf-8") as f:
    f.write(lore_markdown)

print(f"[+] Сгенерирован манифест лора: {md_path}")

voices_to_try = [
    "ru-RU-SvetlanaNeural",
    "ru-RU-DmitryNeural",
    "ru-RU-DariyaNeural"
]

success = False
used_voice = ""

for v in voices_to_try:
    if os.path.exists(audio_path):
        try:
            os.remove(audio_path)
        except OSError:
            pass

    print(f"[*] Синтез через голос: {v}...")
    cmd = [
        "edge-tts",
        "--voice", v,
        "--text", text_content,
        "--write-media", audio_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
        success = True
        used_voice = v
        break
    else:
        print(f"[-] Ошибка синтеза через {v}. Запись в {TTS_LOG_FILE}")
        log_tts_error(v, res.stderr)

if success:
    print(f"[+] Аудиодорожка создана: {audio_path} ({os.path.getsize(audio_path)} байт)")
    meta = {
        "artifact_id": artifact_id,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "audio_file": audio_path,
        "md_file": md_path,
        "formula": "0 + 0 = 1",
        "voice": used_voice
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"[+] Метаданные сохранены: {meta_path}")
    print(f"[✓] Артефакт {artifact_id} успешно собран и верифицирован.")
else:
    print(f"[!] Все попытки синтеза завершились сбоем. Проверьте {TTS_LOG_FILE}")
