import os
import requests

key = os.getenv("GEMINI_API_KEY", "")
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.6-flash:generateContent?key={key}"
headers = {"Content-Type": "application/json"}
payload = {
    "contents": [{"parts": [{"text": "Ответь кратко на русском: Ты на связи и готов вести коммерческие переговоры?"}]}]
}

res = requests.post(url, headers=headers, json=payload, timeout=15)
if res.status_code == 200:
    ans = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    print("✅ [УСПЕХ] Модель ответила:")
    print(ans)
else:
    print(f"Ошибка {res.status_code}:", res.text[:250])
