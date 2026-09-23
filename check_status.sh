#!/data/data/com.termux/files/usr/bin/bash
echo "=== ПРОВЕРКА СОСТОЯНИЯ АНТИ-ВАВИЛОН ==="
echo -n "[1] Локальный шлюз (порт 9005): "
pgrep -f "ai_gateway.py" >/dev/null && echo "РАБОТАЕТ (PID: $(pgrep -f "ai_gateway.py"))" || echo "ОСТАНОВЛЕН"

echo -n "[2] Туннель Cloudflared:       "
pgrep -f "cloudflared" >/dev/null && echo "РАБОТАЕТ (PID: $(pgrep -f "cloudflared"))" || echo "ОСТАНОВЛЕН"

echo -e "\n[3] Тест сквозного инференса:"
python3 << 'PYEOF'
import urllib.request, json
url = "https://api.a18.systems/v1/chat/completions"
req = urllib.request.Request(
    url,
    data=b'{"model":"gpt-3.5-turbo","messages":[{"role":"user","content":"status_check"}]}',
    headers={"Authorization": "Bearer promo_f1f69d", "Content-Type": "application/json", "User-Agent": "StatusChecker/1.0"},
    method="POST"
)
try:
    with urllib.request.urlopen(req, timeout=5) as resp:
        res = json.loads(resp.read().decode())
        print(f"  Статус: 200 OK | Баланс: ${res['billing']['balance_remaining_usd']}")
except Exception as e:
    print(f"  Ошибка: {e}")
PYEOF
