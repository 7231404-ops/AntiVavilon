import json, base64, urllib.request, sys
from pathlib import Path

cert_path = Path.home() / ".cloudflared/cert.pem"
if not cert_path.exists():
    print("[-] cert.pem не найден.")
    sys.exit(1)

raw_cert = cert_path.read_text()
token_b64 = raw_cert.replace("-----BEGIN ARGO TUNNEL TOKEN-----", "").replace("-----END ARGO TUNNEL TOKEN-----", "").strip()
decoded = json.loads(base64.b64decode(token_b64).decode("utf-8"))

zone_id = decoded["zoneID"]
api_token = decoded["apiToken"]
headers = {
    "Authorization": f"Bearer {api_token}",
    "Content-Type": "application/json"
}

# 1. Поиск существующего ruleset для фазы http_ratelimit
rulesets_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/rulesets"
req = urllib.request.Request(rulesets_url, headers=headers)

try:
    with urllib.request.urlopen(req) as resp:
        rulesets = json.loads(resp.read().decode("utf-8")).get("result", [])
except urllib.error.HTTPError as e:
    print(f"[-] Ошибка получения rulesets: {e.code} - {e.read().decode('utf-8')}")
    sys.exit(1)

target_ruleset = next((r for r in rulesets if r.get("phase") == "http_ratelimit"), None)

rule_payload = {
    "description": "AntiVavilon Rate Limit - 20 req / 10s per IP",
    "expression": '(http.host eq "api.a18.systems" and http.request.uri.path eq "/v1/chat/completions")',
    "action": "block",
    "ratelimit": {
        "characteristics": ["ip.src"],
        "period": 10,
        "requests_per_period": 20,
        "mitigation_timeout": 60
    },
    "enabled": True
}

if target_ruleset:
    ruleset_id = target_ruleset["id"]
    put_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/rulesets/{ruleset_id}/rules"
    put_req = urllib.request.Request(put_url, data=json.dumps(rule_payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(put_req) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            print(f"[+] Правило Rate Limiting добавлено в ruleset {ruleset_id}:", res.get("success"))
    except urllib.error.HTTPError as e:
        print(f"[-] Ошибка создания правила: {e.code} - {e.read().decode('utf-8')}")
else:
    create_payload = {
        "name": "Zone Rate Limiting Ruleset",
        "kind": "zone",
        "phase": "http_ratelimit",
        "rules": [rule_payload]
    }
    create_req = urllib.request.Request(rulesets_url, data=json.dumps(create_payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(create_req) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            print("[+] Создан новый Rate Limiting Ruleset:", res.get("success"))
    except urllib.error.HTTPError as e:
        print(f"[-] Ошибка создания ruleset: {e.code} - {e.read().decode('utf-8')}")
