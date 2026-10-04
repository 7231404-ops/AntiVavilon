import os
import requests

key = os.getenv("GEMINI_API_KEY", "")
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}"
headers = {"Content-Type": "application/json"}
payload = {
    "contents": [{"parts": [{"text": "Ответь кратко: Ты на связи и готов вести коммерческие переговоры?"}]}]
}

try:
    res = requests.post(url, headers=headers, json=payload, timeout=15)
    if res.status_code == 200:
        ans = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        print("✅ [УСПЕХ] Gemini ядро подключено и отвечает:")
        print(ans)
    else:
        print(f"Ошибка HTTP {res.status_code}:", res.text[:200])
except Exception as e:
    print("Ошибка соединения:", str(e))
