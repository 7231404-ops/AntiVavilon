file_path = "/data/data/com.termux/files/home/AntiVavilon/start_all.sh"
with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

bot_cmd = 'nohup python3 ~/AntiVavilon/tg_radio_bot.py > ~/AntiVavilon/tg_bot.log 2>&1 &'

if "tg_radio_bot.py" not in code:
    code = code.replace('pkill -9 -f cloudflared', 'pkill -9 -f cloudflared\npkill -9 -f tg_radio_bot.py')
    code = code.replace('nohup python3 ~/AntiVavilon/radio_web_station.py', f'{bot_cmd}\nnohup python3 ~/AntiVavilon/radio_web_station.py')
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(code)
    print("[✓] Telegram-бот внесен в сценарий автозапуска start_all.sh!")
