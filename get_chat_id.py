import requests
import time

TOKEN = open("telegram_bot_token.txt").read().strip()
URL = f"https://api.telegram.org/bot{TOKEN}/getUpdates"

def main():
    print("Ожидаю сообщение боту...")
    last_update_id = 0
    while True:
        try:
            resp = requests.get(URL, params={"offset": last_update_id + 1, "timeout": 30}).json()
            for update in resp.get("result", []):
                if "message" in update:
                    chat_id = update["message"]["chat"]["id"]
                    print(f"✅ chat_id: {chat_id}")
                    last_update_id = update["update_id"]
        except Exception as e:
            print("Ошибка:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
