#!/usr/bin/env python3
import subprocess
import os

SITE_DIR = os.path.expanduser("~/AntiVavilon/public_site")
DOMAIN = "showcase.a18.systems"

def deploy_showcase():
    if not os.path.exists(SITE_DIR):
        os.makedirs(SITE_DIR, exist_ok=True)
    
    cname_file = os.path.join(SITE_DIR, "CNAME")
    with open(cname_file, "w") as f:
        f.write(DOMAIN)

    try:
        cmd = f"surge -p {SITE_DIR} -d {DOMAIN}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        output = result.stderr or result.stdout
        if "Success!" in output or "Published to" in output:
            print(f"🚀 Витрина A18 OS успешно обновлена: https://{DOMAIN}")
            return True
        elif "Rate limited" in output:
            print(f"⏳ Достигнут лимит Surge. Повторный деплой доступен через 15 минут.")
            print(f"🌐 Текущий сайт работает: https://{DOMAIN}")
            return False
        else:
            print(f"❌ Ответ Surge:\n{output}")
            return False
    except Exception as e:
        print(f"❌ Исключение: {e}")
        return False

if __name__ == "__main__":
    deploy_showcase()
