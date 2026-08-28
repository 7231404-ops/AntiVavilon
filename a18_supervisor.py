import subprocess, time, os

SERVICES = {
    "radio": "python3 ~/AntiVavilon/real_radio_player.py",
    "web3d": "python3 ~/AntiVavilon/web3d_server.py",
    "bot": "python3 ~/AntiVavilon/a18_admin_bot.py",
    "auto_engine": "python3 ~/AntiVavilon/a18_auto_engine.py"
}

processes = {}

def start_service(name, cmd):
    expanded_cmd = os.path.expanduser(cmd)
    processes[name] = subprocess.Popen(expanded_cmd, shell=True)

def main():
    for name, cmd in SERVICES.items():
        start_service(name, cmd)

    while True:
        time.sleep(5)
        for name, cmd in SERVICES.items():
            proc = processes.get(name)
            if proc is None or proc.poll() is not None:
                start_service(name, cmd)

if __name__ == "__main__":
    main()
