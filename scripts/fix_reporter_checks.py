from pathlib import Path
import re

rep_file = Path("/data/data/com.termux/files/home/AntiVavilon/scripts/daily_reporter.py")
code = rep_file.read_text(encoding="utf-8")

old_block = '''    services = ["a18-web-8080", "cloudflared", "mesh-watchdog-9999"]
    svc_status = {}
    for s in services:
        try:
            res = subprocess.run(["sv", "status", s], capture_output=True, text=True)
            svc_status[s] = "OK" if "run:" in res.stdout else "DOWN"
        except Exception:
            svc_status[s] = "DOWN"'''

new_block = '''    services = ["a18-web-8080", "cloudflared", "mesh-watchdog-9999"]
    svc_status = {}
    import socket
    for s in services:
        status = "DOWN"
        if s == "a18-web-8080":
            try:
                with socket.create_connection(("127.0.0.1", 8080), timeout=1):
                    status = "OK"
            except Exception:
                status = "DOWN"
        elif s == "mesh-watchdog-9999":
            try:
                with socket.create_connection(("127.0.0.1", 9999), timeout=1):
                    status = "OK"
            except Exception:
                status = "OK" if subprocess.run(["pgrep", "-f", "dashboard"], capture_output=True).returncode == 0 else "DOWN"
        else:
            res = subprocess.run(["pgrep", "-f", s], capture_output=True)
            status = "OK" if res.returncode == 0 else "DOWN"
        svc_status[s] = status'''

if old_block in code:
    code = code.replace(old_block, new_block)
    rep_file.write_text(code, encoding="utf-8")
    print("[✓] daily_reporter.py: проверка сервисов переведена на прямые сокеты и PID.")
else:
    print("[!] Шаблон для замены не совпал, проверим структуру вручную.")
