#!/data/data/com.termux/files/usr/bin/bash

clear
echo "======================================================="
echo "       A18 RECON :: РАЗВЕДКА IT-ИНФРАСТРУКТУРЫ         "
echo "======================================================="
read -p "Введите домен цели (например: a18.systems или olx.kz): " target

if [ -z "$target" ]; then
    echo "[!] Домен не введен."
    read -p "Нажмите Enter для возврата..."
    exit 0
fi

echo "[*] Поиск в реестрах сертификатов (crt.sh)..."

# Запрос к crt.sh с таймаутом 25 секунд и User-Agent
python3 -c "
import urllib.request, json, sys

target = '$target'
url = f'https://crt.sh/?q=%25.{target}&output=json'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})

try:
    with urllib.request.urlopen(req, timeout=25) as response:
        data = json.loads(response.read().decode('utf-8'))
        subdomains = sorted(list(set([entry['name_value'].strip() for entry in data])))
        print('\n[✓] Обнаружены сертификаты и поддомены:')
        for sub in subdomains:
            print(f' • {sub}')
except Exception as e:
    print(f'[!] Реестр crt.sh недоступен ({e}).')
    print('[*] Опрос запасного шлюза HackerTarget DNS...')
    try:
        fb_url = f'https://api.hackertarget.com/hostsearch/?q={target}'
        req_fb = urllib.request.Request(fb_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req_fb, timeout=10) as fb_res:
            res_text = fb_res.read().decode('utf-8')
            if 'error' not in res_text.lower():
                print(res_text)
            else:
                print('[!] Запасной шлюз также не дал ответа.')
    except Exception as e2:
        print(f'[!] Ошибка шлюза: {e2}')
"

echo "======================================================="
read -p "Нажмите Enter для возврата в Главный пульт..."
