import os
import re
import json
import urllib.request
import urllib.parse
import urllib.error

BASE_DIR = os.path.expanduser("~/AntiVavilon")
ENV_PATH = os.path.join(BASE_DIR, ".env")

def load_gemini_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "")
    if not key and os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GEMINI_API_KEY=") or ("GEMINI_API_KEY" in line and "=" in line):
                    _, v = line.split("=", 1)
                    key = v.strip().split("#")[0].strip().strip('"').strip("'")
                    break
    # Удаляем любые не-ASCII символы, пробелы и комментарии
    key = re.sub(r'[^a-zA-Z0-9_\-]', '', key)
    return key

def ask_gemini(prompt: str, system_instruction: str = "", model: str = "gemini-2.0-flash") -> str:
    api_key = load_gemini_key()
    if not api_key:
        return "⚠️ GEMINI_API_KEY не найден в .env. Добавьте GEMINI_API_KEY=\"AIzaSy...\" в .env"

    safe_key = urllib.parse.quote(api_key, safe='')
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={safe_key}"
    
    contents = [{"parts": [{"text": prompt}]}]
    payload = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 800
        }
    }
    
    if system_instruction:
        payload["systemInstruction"] = {
            "parts": [{"text": system_instruction}]
        }
    
    data_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    
    req = urllib.request.Request(
        url,
        data=data_bytes,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "A18-Systems/3.0"
        }
    )
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            res_data = json.loads(resp.read().decode("utf-8"))
            candidates = res_data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    return parts[0].get("text", "").strip()
            return "Пустой ответ от модели Gemini."
    except urllib.error.HTTPError as e:
        err_text = e.read().decode("utf-8", errors="ignore")
        return f"⚠️ Ошибка Gemini API ({e.code}): {err_text[:200]}"
    except Exception as e:
        return f"⚠️ Ошибка сети: {e}"

if __name__ == "__main__":
    print("\n🧠 [A18 Gemini Test] Отправка тестового запроса...")
    ans = ask_gemini(
        "Напиши короткий слоган для Радио-102 в Костанае (1 предложение).",
        "Ты ИИ-редактор радиостанции Радио-102."
    )
    print(f"🤖 Ответ Gemini:\n{ans}\n")
