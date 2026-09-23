#!/data/data/com.termux/files/usr/bin/bash
set -e

WORK_DIR="$HOME/AntiVavilon"
LOG_FILE="$WORK_DIR/cf_run.log"
CONFIG_FILE="$HOME/.cloudflared/config.yml"
TUNNEL_ID="811ee890-302a-4a47-8e77-30fbd3ed88da"

mkdir -p "$WORK_DIR"

echo "========================================================"
echo "   [Anti-Вавилон] Автоматизированное развёртывание      "
echo "========================================================"

# --- 1. СИНХРОНИЗАЦИЯ DNS И EDGE INGRESS ЧЕРЕЗ CLOUDFLARE API ---
echo -e "\n=== [1/4] Синхронизация DNS и Edge Ingress через API ==="
python3 - << 'PYEOF'
import json, base64, urllib.request, sys
from pathlib import Path

cert_path = Path.home() / ".cloudflared/cert.pem"
if not cert_path.exists():
    print("[-] Ошибка: ~/.cloudflared/cert.pem не найден.")
    sys.exit(1)

tunnel_id = "811ee890-302a-4a47-8e77-30fbd3ed88da"
raw_cert = cert_path.read_text()
token_b64 = raw_cert.replace("-----BEGIN ARGO TUNNEL TOKEN-----", "").replace("-----END ARGO TUNNEL TOKEN-----", "").strip()
decoded = json.loads(base64.b64decode(token_b64).decode("utf-8"))

account_id = decoded["accountID"]
zone_id = decoded["zoneID"]
api_token = decoded["apiToken"]
headers = {"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"}

# 1.1 Синхронизация DNS CNAME записей
hosts = ["api.a18.systems", "a18.a18.systems"]
for host in hosts:
    sub = host.split(".")[0]
    list_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records?name={host}"
    req = urllib.request.Request(list_url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        records = json.loads(resp.read().decode("utf-8")).get("result", [])
    
    for r in records:
        print(f"[*] Удаление устаревшей DNS: {host} (ID: {r['id']})")
        del_req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records/{r['id']}", headers=headers, method="DELETE")
        urllib.request.urlopen(del_req)

    print(f"[*] Создание CNAME (proxied): {host} -> {tunnel_id}.cfargotunnel.com")
    create_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records"
    payload = {
        "type": "CNAME",
        "name": sub,
        "content": f"{tunnel_id}.cfargotunnel.com",
        "ttl": 1,
        "proxied": True
    }
    create_req = urllib.request.Request(create_url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(create_req) as cr_resp:
        res = json.loads(cr_resp.read().decode("utf-8"))
        print(f"[+] DNS-маршрут {host} активен: {res.get('success')}")

# 1.2 Синхронизация Edge Ingress
ingress_payload = {
    "config": {
        "ingress": [
            {
                "hostname": "api.a18.systems",
                "service": "http://127.0.0.1:9005",
                "originRequest": {"httpHostHeader": "localhost", "noTLSVerify": True}
            },
            {
                "hostname": "a18.a18.systems",
                "service": "http://127.0.0.1:9005",
                "originRequest": {"httpHostHeader": "localhost", "noTLSVerify": True}
            },
            {
                "service": "http://127.0.0.1:9005",
                "originRequest": {"httpHostHeader": "localhost", "noTLSVerify": True}
            }
        ]
    }
}

cfg_url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/cfd_tunnel/{tunnel_id}/configurations"
cfg_req = urllib.request.Request(cfg_url, data=json.dumps(ingress_payload).encode("utf-8"), headers=headers, method="PUT")
with urllib.request.urlopen(cfg_req) as cfg_resp:
    res = json.loads(cfg_resp.read().decode("utf-8"))
    print(f"[+] Edge Ingress обновлен до версии: {res.get('result', {}).get('version')}")
PYEOF

# --- 2. ОБНОВЛЕНИЕ ЛОКАЛЬНОГО CONFIG.YML ---
echo -e "\n=== [2/4] Формирование локального config.yml ==="
cat << YAMLEOF > "$CONFIG_FILE"
tunnel: $TUNNEL_ID
credentials-file: /data/data/com.termux/files/home/.cloudflared/$TUNNEL_ID.json

ingress:
  - hostname: api.a18.systems
    service: http://127.0.0.1:9005
    originRequest:
      httpHostHeader: localhost
      noTLSVerify: true
  - hostname: a18.a18.systems
    service: http://127.0.0.1:9005
    originRequest:
      httpHostHeader: localhost
      noTLSVerify: true
  - service: http://127.0.0.1:9005
    originRequest:
      httpHostHeader: localhost
      noTLSVerify: true
YAMLEOF
echo "[+] Файл $CONFIG_FILE успешно записан."

# --- 3. ПЕРЕЗАПУСК ДЕМОНА CLOUDFLARED ---
echo -e "\n=== [3/4] Перезапуск фонового процесса туннеля ==="
pkill -9 -f "cloudflared" 2>/dev/null || true
sleep 1
rm -f "$LOG_FILE"

nohup cloudflared tunnel \
  --config "$CONFIG_FILE" \
  --protocol http2 \
  run "$TUNNEL_ID" > "$LOG_FILE" 2>&1 &

disown -a
sleep 5

echo "[+] Активные соединения туннеля:"
tail -n 6 "$LOG_FILE" | grep -E "Registered tunnel connection|Updated to new configuration" || tail -n 4 "$LOG_FILE"

# --- 4. СКВОЗНОЙ КОНТРОЛЬНЫЙ ТЕСТ ИНФЕРЕНСА ---
echo -e "\n=== [4/4] Проверка работоспособности инференса ==="
echo "--- Локальный тест шлюза (127.0.0.1:9005) ---"
curl -s -X POST "http://127.0.0.1:9005/v1/chat/completions" \
  -H "Authorization: Bearer promo_f1f69d" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-3.5-turbo","messages":[{"role":"user","content":"Анти-Вавилон, статус контура?"}]}'

echo -e "\n\n--- Публичный тест через api.a18.systems ---"
curl -s -X POST "https://api.a18.systems/v1/chat/completions" \
  -H "Authorization: Bearer promo_f1f69d" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-3.5-turbo","messages":[{"role":"user","content":"Тест сквозного канала."}]}'

echo -e "\n\n========================================================"
echo "[+] Контур полностью сконфигурирован и готов к работе."
echo "========================================================"
