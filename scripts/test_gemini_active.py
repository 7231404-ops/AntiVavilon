import os
import requests

key = os.getenv("GEMINI_API_KEY", "")

# 1. N-choufou les modèles disponibles
list_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={key}"
r = requests.get(list_url, timeout=10)
models = []
if r.status_code == 200:
    for m in r.json().get("models", []):
        if "generateContent" in m.get("supportedGenerationMethods", []):
            models.append(m["name"].replace("models/", ""))

print(f"Modèles disponibles: {models[:5]}")

target_model = "gemini-2.5-flash" if "gemini-2.5-flash" in models else (models[0] if models else "gemini-2.5-flash")
print(f"Target model: {target_model}")

# 2. Test generation
url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent?key={key}"
headers = {"Content-Type": "application/json"}
payload = {
    "contents": [{"parts": [{"text": "Réponds en une phrase: Es-tu prêt pour les négociations commerciales?"}]}]
}

res = requests.post(url, headers=headers, json=payload, timeout=15)
if res.status_code == 200:
    ans = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    print("✅ [NAJAH] Jawaba l-model:")
    print(ans)
else:
    print(f"Erreur HTTP {res.status_code}:", res.text[:200])
