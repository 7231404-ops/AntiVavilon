import requests
import json

url = "http://127.0.0.1:9005/v1/chat/completions"
headers = {
    "Authorization": "Bearer a18_sk_0f6f126446fa30e366923caa92428cb3",
    "Content-Type": "application/json"
}
payload = {
    "model": "qwen3-32b-a18",
    "messages": [{"role": "user", "content": "Тестовый запрос B2B шлюза. Ответь кратко."}]
}

try:
    r = requests.post(url, headers=headers, json=payload, timeout=10)
    print("Статус ответа:", r.status_code)
    print("Тело ответа:", r.text)
except Exception as e:
    print("Ошибка запроса:", e)
