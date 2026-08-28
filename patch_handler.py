file_path = "/data/data/com.termux/files/home/AntiVavilon/radio_web_station.py"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Добавляем заголовки X-Forwarded-For и геолокацию в API
old_api = 'elif self.path == "/api/playlist":'
new_api = '''elif self.path == "/api/playlist":
                client_ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
                geo = get_geo_info(client_ip)'''

if old_api in content and "client_ip =" not in content:
    content = content.replace(old_api, new_api)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("[✓] Обработчик запросов обновлен с поддержкой гео-определения IP")
else:
    print("[!] Изменения уже внесены или структура файла отличается")
