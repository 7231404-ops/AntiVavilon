import re

file_path = "/data/data/com.termux/files/home/AntiVavilon/radio_web_station.py"

with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

geoip_code = """
import urllib.request
import json

def get_geo_info(ip):
    if ip in ["127.0.0.1", "localhost", "::1"]:
        return {"city": "Костанай", "country": "Казахстан"}
    try:
        url = f"http://ip-api.com/json/{ip}?lang=ru"
        req = urllib.request.urlopen(url, timeout=2)
        data = json.loads(req.read().decode())
        if data.get("status") == "success":
            return {"city": data.get("city", "Костанай"), "country": data.get("country", "Казахстан")}
    except Exception:
        pass
    return {"city": "Костанай", "country": "Казахстан"}
"""

if "def get_geo_info" not in code:
    code = geoip_code + "\n" + code

with open(file_path, "w", encoding="utf-8") as f:
    f.write(code)

print("[✓] Функция GeoIP успешно добавлена в radio_web_station.py")
