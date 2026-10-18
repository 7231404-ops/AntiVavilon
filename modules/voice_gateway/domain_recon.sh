#!/data/data/com.termux/files/usr/bin/bash
TARGET=$1
if [ -z "$TARGET" ]; then
    echo "Использование: bash domain_recon.sh [домен_компании.kz]"
    exit 1
fi

echo "[*] Поиск в реестрах сертификатов для: $TARGET ..."
python3 -c "
import sys, json, urllib.request

target = '$TARGET'
url = f'https://crt.sh/?q={target}&output=json'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})

try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        subdomains = set()
        for item in data:
            names = item.get('name_value', '').split('\n')
            for name in names:
                name = name.strip()
                if name:
                    subdomains.add(name)
        if subdomains:
            for sub in sorted(list(subdomains))[:25]:
                print(sub)
        else:
            print('[!] Реестр вернул пустой список записей.')
except Exception as e:
    print(f'[!] Ошибка при получении данных: {e}')
"
echo "[✓] Проверка завершена."
