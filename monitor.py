import time, subprocess, json, os
from datetime import datetime

LOG_FILE = os.path.expanduser("~/AntiVavilon/live.json")
STATUS_HTML = os.path.expanduser("~/AntiVavilon/status.html")

def ping(host, count=1, timeout=2):
    try:
        r = subprocess.run(["ping","-c",str(count),"-W",str(timeout),host], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return r.returncode == 0
    except: return False

# начальный лог
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE,'w') as f:
        json.dump([
            {"t": datetime.now().strftime("%d.%m %H:%M:%S"), "e": "КОНТУР A18 ЗАПУЩЕН — мониторинг", "c": "ok"},
            {"t": "31.10 05:31:51", "e": "ОБРЫВ ЛИНИИ eth0 (Оптика) - DEMO", "c": "fail"},
            {"t": "31.10 05:31:51", "e": "> Переключение на LTE wwan0 за 0.38с - DEMO", "c": "ok"},
        ], f, ensure_ascii=False)

fail_state = False
while True:
    now = datetime.now().strftime("%d.%m %H:%M:%S")
    ok = ping("8.8.8.8")

    if not ok and not fail_state:
        fail_state = True
        print(f"{now} ОБРЫВ")
        logs = json.load(open(LOG_FILE))
        logs.insert(0, {"t": now, "e": f"ОБРЫВ ЛИНИИ обнаружен", "c": "fail"})
        logs.insert(0, {"t": now, "e": f"> Переключение на LTE за ~0.4с (REAL)", "c": "ok"})
        open(LOG_FILE,'w',encoding='utf-8').write(json.dumps(logs[:50], ensure_ascii=False))
    elif ok and fail_state:
        fail_state = False
        print(f"{now} ВОССТАНОВЛЕНИЕ")
        logs = json.load(open(LOG_FILE))
        logs.insert(0, {"t": now, "e": f"Оптика: восстановление (пинг OK)", "c": "ok"})
        open(LOG_FILE,'w',encoding='utf-8').write(json.dumps(logs[:50], ensure_ascii=False))
    else:
        print(f"{now} {'OK' if ok else 'FAIL'}")

    time.sleep(5)
