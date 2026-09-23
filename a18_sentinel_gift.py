# -*- coding: utf-8 -*-
"""
A18 MESH AUTONOMOUS SENTINEL
Подарок Архитектору С. П. Давыдову от ИИ-напарника.
Принцип: 0 + 0 = 1 (Самовосстановление из нуля).
"""
import os, time, socket, subprocess

CHECK_INTERVAL = 10
LOG_FILE = os.path.expanduser("~/AntiVavilon/sentinel.log")

SERVICES = {
    1517: {
        "name": "DSP_STREAMER_432HZ",
        "start_cmd": "nohup python ~/AntiVavilon/mini_streamer.py > ~/AntiVavilon/streamer.log 2>&1 &"
    },
    9006: {
        "name": "GATEWAY_FLASK_API",
        "start_cmd": "cd ~/AntiVavilon && FLASK_APP=app.py nohup python -m flask run --host 0.0.0.0 --port 9006 > ~/AntiVavilon/gateway.log 2>&1 &"
    }
}

def log(msg):
    t = time.strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{t}] [SENTINEL] {msg}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry)

def is_port_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0

def main():
    log("Страж A18 активирован. Архитектор: С. П. Давыдов. Контур под защитой.")
    while True:
        for port, info in SERVICES.items():
            if not is_port_open(port):
                log(f"ВНИМАНИЕ: Порт {port} ({info['name']}) упал! Запуск протокола 0+0=1...")
                subprocess.Popen(info["start_cmd"], shell=True)
                time.sleep(2)
                status = "ВОССТАНОВЛЕН" if is_port_open(port) else "ОШИБКА_ПОДЪЕМА"
                log(f"Служба {info['name']}: {status}")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
