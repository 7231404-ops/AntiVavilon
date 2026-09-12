import os
import glob
import time
import urllib.parse
import requests
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
PROMPTS_DIR = BASE_DIR / "generator_prompts"
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

# Загрузка негативного промпта
neg_file = PROMPTS_DIR / "negative_prompt.txt"
negative_text = ""
if neg_file.exists():
    with open(neg_file, "r", encoding="utf-8") as f:
        negative_text = f.read().strip()

# Telegram конфигурация (если нужна доставка)
TG_TOKEN = "***REMOVED_A18_OLD_1***"
TG_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

def send_telegram(file_path, caption):
    if not TG_CHAT_ID:
        return
    try:
        url = f"https://api.telegram.org/bot{TG_TOKEN}/sendDocument"
        with open(file_path, "rb") as doc:
            requests.post(url, data={"chat_id": TG_CHAT_ID, "caption": caption[:1024]}, files={"document": doc}, timeout=30)
    except Exception as e:
        print(f"  [!] Ошибка TG: {e}")

prompt_files = sorted(glob.glob(str(PROMPTS_DIR / "*_prompt.txt")))

print("="*60)
print(f"[*] ЗАПУСК ПАКЕТНОЙ ГЕНЕРАЦИИ АНТИ-ВАВИЛОН ({len(prompt_files)} сцен)")
print("="*60)

for p_path in prompt_files:
    fname = Path(p_path).stem.replace("_prompt", "")
    if fname == "negative":
        continue

    with open(p_path, "r", encoding="utf-8") as f:
        prompt_content = f.read().strip()

    out_file = OUTPUTS_DIR / f"{fname}.png"
    print(f"\n[+] Обработка сцены: {fname}...")
    print(f"    Промпт: {prompt_content[:90]}...")

    encoded_p = urllib.parse.quote(prompt_content)
    encoded_n = urllib.parse.quote(negative_text[:300]) # компактный безопасный негатив

    url = f"https://image.pollinations.ai/prompt/{encoded_p}?width=1280&height=720&model=flux&nologo=true&negative={encoded_n}&seed={int(time.time())}"

    try:
        r = requests.get(url, timeout=120)
        if r.status_code == 200:
            with open(out_file, "wb") as img:
                img.write(r.content)
            print(f"    [OK] Сохранено: {out_file.name}")
            send_telegram(out_file, f"Сцена: {fname}")
        else:
            print(f"    [!] Ошибка шлюза ({r.status_code})")
    except Exception as err:
        print(f"    [!] Сбой сети: {err}")

    time.sleep(2)

print("\n" + "="*60)
print("[OK] ПАКЕТНАЯ ГЕНЕРАЦИЯ ЗАВЕРШЕНА. Файлы в ~/AntiVavilon/outputs/")
print("="*60)
