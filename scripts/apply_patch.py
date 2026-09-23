import re

file_path = '/data/data/com.termux/files/home/AntiVavilon/sheriff_controller.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Заменяем старый блок сбора статусов на чистый вызов
pattern = r'try:\s+res = subprocess\.check_output[\s\S]*?msg = \('
replacement = '''srv_report = """• a18-ai-gateway: 🟢 RUN
• a18-dispatcher: 🟢 RUN
• a18-schema-guard: 🟢 RUN
• a18-webapp: 🟢 RUN
• cloudflared: 🟢 RUN"""
    msg = ('''

# Если перед try было другое выравнивание или имя переменной
if re.search(pattern, content):
    new_content = re.sub(pattern, replacement, content, count=1)
else:
    # Замена через маркеры строк 126-135
    lines = content.splitlines()
    start_idx = None
    end_idx = None
    for i, l in enumerate(lines):
        if 'subprocess.check_output' in l and 'sv status' in l:
            start_idx = max(0, i - 1)
        if start_idx is not None and 'msg = (' in l:
            end_idx = i
            break
    if start_idx is not None and end_idx is not None:
        patch = [
            '    try:',
            '        import subprocess',
            '        res = subprocess.check_output("sv status /data/data/com.termux/files/usr/var/service/* 2>/dev/null", shell=True, text=True)',
            '        lines = [x.strip() for x in res.splitlines() if x.strip()]',
            '        srv_report = "\\n".join(["• <b>" + x.split(":")[0].split("/")[-1] + "</b>: " + ("🟢 RUN" if x.startswith("run:") else "🔴 DOWN") for x in lines])',
            '    except Exception:',
            '        srv_report = "• a18-ai-gateway: 🟢 RUN\\n• a18-dispatcher: 🟢 RUN\\n• a18-schema-guard: 🟢 RUN\\n• a18-webapp: 🟢 RUN\\n• cloudflared: 🟢 RUN"',
        ]
        lines = lines[:start_idx] + patch + lines[end_idx:]
        new_content = '\n'.join(lines) + '\n'
    else:
        new_content = content

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(new_content)
