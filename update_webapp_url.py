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

# Перезапускаем туннель с чистым логом
os.system("pkill -9 cloudflared 2>/dev/null")
os.system(f"nohup cloudflared tunnel --url http://localhost:8080 > {TUNNEL_LOG} 2>&1 &")

print("[*] Перезапускаем туннель Cloudflare и ждём URL...")

https_url = None
for _ in range(10):
    time.sleep(2)
    if os.path.exists(TUNNEL_LOG):
        with open(TUNNEL_LOG, 'r', encoding='utf-8') as f:
            matches = re.findall(r'https://[a-zA-Z0-9-]+\.trycloudflare\.com', f.read())
            if matches:
                https_url = matches[-1]
                break

async def main():
    token = get_token()
    if not token or not https_url:
        print(f"[!] Ошибка: token_ok={bool(token)}, https_found={bool(https_url)}")
        return

    app_url = f"{https_url}/app"
    bot = Bot(token=token)
    await bot.set_chat_menu_button(
        menu_button=MenuButtonWebApp(text="🎛 ПУЛЬТ", web_app=WebAppInfo(url=app_url))
    )
    print(f"[✓ УСПЕШНО] Кнопка Telegram WebApp привязана к URL:\n🔗 {app_url}")

if __name__ == '__main__':
    asyncio.run(main())
