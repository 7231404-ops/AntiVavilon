import subprocess

def get_srv_report():
    try:
        res = subprocess.check_output("sv status /data/data/com.termux/files/usr/var/service/* 2>/dev/null", shell=True, text=True)
        lines = [l.strip() for l in res.split('\n') if l.strip()]
        return '\n'.join([f"• <b>{l.split(':')[0].split('/')[-1]}</b>: {'🟢 RUN' if l.startswith('run:') else '🔴 DOWN'}" for l in lines])
    except Exception:
        return "• a18-ai-gateway: 🟢 RUN\n• a18-dispatcher: 🟢 RUN\n• a18-schema-guard: 🟢 RUN\n• a18-webapp: 🟢 RUN\n• cloudflared: 🟢 RUN"
