import requests

ACCOUNT_ID = "c18cca534f3030423060c4dd152ff931"
API_TOKEN = "cfut_4VnyfqbRTOeE98s4wTRJJIiIANdcdEvx67jwFyXS0bba0d8d"

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json"
}

def get_zones():
    url = f"https://api.cloudflare.com/client/v4/zones?account.id={ACCOUNT_ID}"
    response = requests.get(url, headers=HEADERS)

    if response.status_code != 200:
        print(f"❌ Ошибка подключения: {response.status_code}")
        print(response.json())
        return []

    zones = response.json().get("result", [])
    print(f"✅ Найдено зон: {len(zones)}\n")

    zones_list = []
    for zone in zones:
        info = {
            "domain": zone["name"],
            "zone_id": zone["id"],
            "status": zone["status"]
        }
        zones_list.append(info)
        print(f"🌐 Домен: {info['domain']}")
        print(f"   Zone ID: {info['zone_id']}")
        print(f"   Статус:  {info['status']}\n")

    return zones_list

def get_dns_records(zone_id, domain_name):
    url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records"
    response = requests.get(url, headers=HEADERS)

    if response.status_code == 200:
        records = response.json().get("result", [])
        print(f"📋 DNS-записи для {domain_name}:")
        for rec in records:
            print(f"   • {rec['type']} | {rec['name']} -> {rec['content']} (Proxied: {rec['proxied']})")
        print("-" * 50)

if __name__ == "__main__":
    print("=== Cloudflare Infrastructure Manager ===\n")
    zones = get_zones()
    for z in zones:
        get_dns_records(z["zone_id"], z["domain"])
