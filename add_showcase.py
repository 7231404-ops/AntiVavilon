import requests

API_TOKEN = "cfut_weeKgmQ7RBx1JZrjkbjZf6yNCJaQTUMNghqUfnFD5b333af4"
ZONE_ID = "bf3efd7c6a6bef1eb9f283eb110bdbd0"  # a18.systems

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json"
}

def add_cname():
    url = f"https://api.cloudflare.com/client/v4/zones/{ZONE_ID}/dns_records"
    payload = {
        "type": "CNAME",
        "name": "showcase",                 # showcase.a18.systems
        "content": "na-west1.surge.sh",      # Цель для Surge
        "ttl": 1,                           # Auto TTL
        "proxied": False                    # DNS Only (серый облачек)
    }
    
    response = requests.post(url, headers=HEADERS, json=payload)
    data = response.json()
    
    if response.status_code == 200 and data.get("success"):
        rec = data["result"]
        print(f"✅ CNAME запись создана: {rec['name']} -> {rec['content']}")
    else:
        print(f"❌ Ошибка Cloudflare:")
        print(data.get("errors"))

if __name__ == "__main__":
    add_cname()
