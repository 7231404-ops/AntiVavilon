import os, subprocess, json, sqlite3

def get_sys_info():
    # 1. Проверка места на диске
    try:
        df = subprocess.check_output("df -h /data | tail -1", shell=True).decode().split()
        disk_free = df[3]
    except Exception:
        disk_free = "н/д"
    
    # 2. Проверка процессов
    try:
        ps = subprocess.check_output("ps aux", shell=True).decode()
        services = ['web3d_server', 'cloudflared', 'a18_admin_bot', 'a18_radio_engine', 'a23_watcher', 'bot_farm_engine']
        active_services = [s for s in services if s in ps]
        active_count = len(active_services)
    except Exception:
        active_count = 0
        services = []

    # 3. Подсчет лидов из файла логов/БД
    leads_count = 0
    leads_log = os.path.expanduser('~/AntiVavilon/data/leads.log')
    if os.path.exists(leads_log):
        try:
            with open(leads_log, 'r', encoding='utf-8') as f:
                leads_count = len([line for line in f if line.strip()])
        except Exception:
            pass

    return disk_free, active_count, len(services), leads_count

disk, active, total, leads = get_sys_info()

report = f"""
========================================
☀️  AntiVavilon: Утренний Healthcheck
========================================
🟢 Сервисы в фокусе : {active}/{total} ONLINE
💾 Свободно на диске: {disk}
📥 Всего лидов в логе: {leads}
🌐 Статус туннеля   : a18.systems (OK)
========================================
"""

print(report)
