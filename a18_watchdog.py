import os
import time
import subprocess

BASE_DIR = os.path.expanduser("~/AntiVavilon")

SERVICES = [
    {"name": "telegram_core", "cmd": "python3 telegram_core.py", "log": "core_bot.log"},
    {"name": "a18_server_8888", "cmd": "python3 a18_server_8888.py", "log": "server_8888.log"},
    {"name": "a18_kaspi_listener", "cmd": "python3 a18_kaspi_listener.py", "log": "kaspi.log"},
    {"name": "a18_tunnel", "cmd": "python3 a18_tunnel.py", "log": "tunnel.log"}
]

def is_running(proc_name):
    out = subprocess.check_output(f"ps -ef | grep '{proc_name}.py' | grep -v grep | grep -v 'a18_watchdog.py'", shell=True).decode()
    return len(out.strip()) > 0

while True:
    for s in SERVICES:
        if not is_running(s["name"]):
            log_file = os.path.join(BASE_DIR, s["log"])
            subprocess.Popen(f"cd {BASE_DIR} && nohup {s['cmd']} >> {log_file} 2>&1 &", shell=True)
    time.sleep(30)
