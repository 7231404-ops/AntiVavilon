import os
import re
import subprocess
import json
import time

ALERT_SCRIPT = os.path.expanduser('~/AntiVavilon/send_tg_alert.sh')
METRICS_LOG = os.path.expanduser('~/AntiVavilon/logs/cron_metrics.log')

DEMONS = [
    ("Радио-ядро", "a18_radio_engine.py"),
    ("Watcher A23", "a23_watcher.py"),
    ("Веб-интерфейс", "a18_interface.py"),
    ("Ферма ботов", "bot_farm_engine.py"),
    ("Пульт TG", "a18_admin_bot.py")
]

def get_process_uptime(script_name):
    cmd = f"ps -o etime,args -A | grep '{script_name}' | grep -v grep | awk '{{print $1}}' | head -n 1"
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    uptime = res.stdout.strip()
    return uptime if uptime else None

def get_disk_info():
    res = subprocess.run("df -h $HOME | tail -1", shell=True, capture_output=True, text=True)
    parts = res.stdout.split()
    if len(parts) >= 5:
        used_p = int(parts[4].replace('%', ''))
        disk_badge = "🟢" if used_p < 80 else ("🟡" if used_p < 90 else "🔴")
        return f"{disk_badge} {parts[2]} / {parts[1]} (Свободно: <b>{parts[3]}</b>, Использовано: {parts[4]})"
    return "⚪ N/A"

def get_cron_stats():
    ok_count, fail_count, broken_count = 0, 0, 0
    if os.path.exists(METRICS_LOG):
        day_ago = time.time() - 86400
        with open(METRICS_LOG, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    if entry.get('timestamp', 0) >= day_ago:
                        status = entry.get('status')
                        if status == 0: ok_count += 1
                        elif status == -1: broken_count += 1
                        else: fail_count += 1
                except Exception: pass
    return ok_count, fail_count, broken_count

def build_dashboard():
    # Демоны
    demon_lines = []
    down_count = 0
    for title, script in DEMONS:
        uptime = get_process_uptime(script)
        if uptime:
            demon_lines.append(f"  ├ 🟢 <b>{title}</b>: <code>{uptime}</code>")
        else:
            down_count += 1
            demon_lines.append(f"  ├ 🔴 <b>{title}</b>: <code>OFFLINE</code>")
    if demon_lines:
        demon_lines[-1] = demon_lines[-1].replace("├", "└")

    # Метрики
    ok_c, fail_c, broken_c = get_cron_stats()
    total_runs = ok_c + fail_c + broken_c
    sla = (ok_c / total_runs * 100) if total_runs > 0 else 100.0

    sla_badge = "🟢" if sla >= 95.0 else ("🟡" if sla >= 85.0 else "🔴")
    disk_str = get_disk_info()
    date_str = time.strftime('%d.%m.%Y %H:%M')

    overall_status = "🟢 <b>КОНТУР СТАБИЛЕН</b>" if down_count == 0 and fail_c == 0 else "🟡 <b>ТРЕБУЕТСЯ ВНИМАНИЕ</b>"
    if down_count > 1 or sla < 80.0:
        overall_status = "🔴 <b>КРИТИЧЕСКИЙ СБОЙ</b>"

    report = (
        f"🎛 <b>A18 MONOLITH // СВОДНЫЙ ДАШБОРД</b>\n"
        f"<i>Фиксация: {date_str}</i>\n"
        f"Статус системы: {overall_status}\n\n"
        f"<b>1. Службы 24/7 (Аптайм):</b>\n"
        + "\n".join(demon_lines) + "\n\n"
        f"<b>2. Планировщик Cron (24ч):</b>\n"
        f"  ├ Запусков: <b>{total_runs}</b>\n"
        f"  ├ ✅ Успешно: <b>{ok_c}</b>\n"
        f"  ├ 🚨 Сбоев: <b>{fail_c}</b>\n"
        f"  ├ ⏸ Cooldown: <b>{broken_c}</b>\n"
        f"  └ {sla_badge} SLA: <b>{sla:.1f}%</b>\n\n"
        f"<b>3. Накопитель:</b>\n"
        f"  └ {disk_str}\n\n"
        f"🤖 <i>AntiVavilon Autonomous Engine</i>"
    )
    return report

if __name__ == '__main__':
    msg = build_dashboard()
    subprocess.run(["bash", ALERT_SCRIPT, msg])
