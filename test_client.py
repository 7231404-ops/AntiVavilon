import urllib.request
import json

url = 'https://454882c2f38ff4.lhr.life/v1/chat/completions'
headers = {
    'Authorization': 'Bearer promo_f1f69d',
    'Content-Type': 'application/json'
}
data = {
    'model': 'gpt-3.5-turbo',
    'messages': [{'role': 'user', 'content': 'Привет, шлюз! Проверка через Python-клиент.'}]
}

req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers)
try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        print("=== ОТВЕТ ШЛЮЗА ===")
        print(res['choices'][0]['message']['content'])
        print("=== БИЛЛИНГ ===")
        print(f"Списано: ${res['billing']['charged_usd']} | Остаток: ${res['billing']['balance_remaining_usd']}")
except Exception as e:
    print(f"Ошибка: {e}")
