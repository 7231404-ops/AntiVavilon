#!/data/data/com.termux/files/usr/bin/bash
set -e
WORK_DIR="$HOME/AntiVavilon"
mkdir -p "$WORK_DIR"

python3 - << 'PYEOF'
import json, base64, urllib.request, sys
from pathlib import Path

cert_path = Path.home() / ".cloudflared/cert.pem"
if not cert_path.exists():
    print("[-] cert.pem не найден")
    sys.exit(1)

raw_cert = cert_path.read_text()
token_b64 = raw_cert.replace("-----BEGIN ARGO TUNNEL TOKEN-----", "").replace("-----END ARGO TUNNEL TOKEN-----", "").strip()
decoded = json.loads(base64.b64decode(token_b64).decode("utf-8"))
account_id = decoded["accountID"]
zone_id = decoded["zoneID"]
api_token = decoded["apiToken"]
headers = {"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"}

# 1. Включение Always Use HTTPS
print("=== Включение Always Use HTTPS ===")
url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/settings/always_use_https"
payload = {"value": "on"}
req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="PATCH")
try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        print(f"Результат: {res.get('success')} - {res.get('result', {}).get('value') if res.get('result') else res.get('errors')}")
except urllib.error.HTTPError as e:
    print(f"Ошибка {e.code}: {e.read().decode('utf-8')}")

# 2. Удаление мусорных DNS-записей
print("\n=== Удаление мусорных DNS ===")
junk_names = [
    "a18.antivavilon.com.a18.systems",
    "api.antivavilon.com.a18.systems",
    "a18-core.antivavilon.com.a18.systems",
    "a18-core.trycloudflare.com.a18.systems"
]
for name in junk_names:
    list_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records?name={name}"
    list_req = urllib.request.Request(list_url, headers=headers)
    with urllib.request.urlopen(list_req) as resp:
        records = json.loads(resp.read().decode("utf-8")).get("result", [])
    if not records:
        print(f"  {name} — записей не найдено")
        continue
    for r in records:
        del_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records/{r['id']}"
        del_req = urllib.request.Request(del_url, headers=headers, method="DELETE")
        try:
            with urllib.request.urlopen(del_req) as del_resp:
                del_res = json.loads(del_resp.read().decode("utf-8"))
                print(f"  Удалена: {name} (ID {r['id']}) — {del_res.get('success')}")
        except urllib.error.HTTPError as e:
            print(f"  Ошибка удаления {name}: {e.code} {e.read().decode('utf-8')}")

# 3. Список всех DNS-записей для проверки
print("\n=== Все DNS-записи зоны ===")
list_all_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records?per_page=100"
req = urllib.request.Request(list_all_url, headers=headers)
with urllib.request.urlopen(req) as resp:
    all_records = json.loads(resp.read().decode("utf-8")).get("result", [])
for r in all_records:
    print(f"  {r['name']}  {r['type']}  ->  {r.get('content','')}  proxied={r.get('proxied')}  (ID: {r['id']})")
PYEOF
