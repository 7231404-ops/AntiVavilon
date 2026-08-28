import os, time, re, asyncio
from telegram import Bot, MenuButtonWebApp, WebAppInfo

BASE_DIR = os.path.expanduser('~/AntiVavilon')
TOKENS_PATH = os.path.join(BASE_DIR, 'tokens.txt')
TUNNEL_LOG = os.path.join(BASE_DIR, 'tunnel.log')

def get_token():
    if os.path.exists(TOKENS_PATH):
        with open(TOKENS_PATH, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and ':' in line:
                    return line
    return None

# Перезапускаем cloudflared
os.system("pkill -9 cloudflared")
os.system(f"nohup cloudflared tunnel --url http://localhost:8080 > {TUNNEL_LOG} 2>&1 &")
print("[*] Запуск туннеля. Ожидаем подтягивания HTTPS URL...")

https_url = None
for _ in range(15):  # Ждем до 30 секунд
    time.sleep(2)
    if os.path.exists(TUNNEL_LOG):
        with open(TUNNEL_LOG, 'r', encoding='utf-8') as f:
            content = f.read()
            match = re.search(r'https://[a-zA-Z0-9-]+\.trycloudflare\.com', content)
            if match:
                https_url = match.group(0)
                break

async def main():
    token = get_token()
    if not token or not https_url:
        print(f"[!] Ошибка: token={bool(token)}, https_url={https_url}")
        print("[!] Проверьте логи туннеля: cat ~/AntiVavilon/tunnel.log")
        return

    app_url = f"{https_url}/app"
    bot = Bot(token=token)
    try:
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(text="🎛 ПУЛЬТ", web_app=WebAppInfo(url=app_url))
        )
        print(f"[✓ SUCCESS] Кнопка WebApp ПУЛЬТ активирована!")
        print(f"🔗 Ссылка PWA: {app_url}")
    except Exception as e:
        print(f"[!] Ошибка установки кнопки: {e}")

if __name__ == '__main__':
    asyncio.run(main())
