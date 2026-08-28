import subprocess
import time
import os

BASE_DIR = os.path.expanduser("~/AntiVavilon")

def check_and_revive(process_name, start_cmd, log_file):
    out = subprocess.getoutput(f"pgrep -f {process_name}")
    if not out.strip():
        print(f"[WATCHDOG] Рестарт упавшего процесса: {process_name}")
        subprocess.Popen(f"nohup {start_cmd} > {os.path.join(BASE_DIR, log_file)} 2>&1 &", shell=True)

while True:
    try:
        check_and_revive("a18_web_remote.py", f"python3 -u {os.path.join(BASE_DIR, 'a18_web_remote.py')}", "web_remote.log")
        check_and_revive("a18_server_8888.py", f"python3 -u {os.path.join(BASE_DIR, 'a18_server_8888.py')}", "radio.log")
    except Exception as e:
        print(f"[WATCHDOG ERR] {e}")
    time.sleep(30)
