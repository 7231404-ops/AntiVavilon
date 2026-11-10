from pathlib import Path
import re

rep_file = Path("/data/data/com.termux/files/home/AntiVavilon/scripts/daily_reporter.py")
code = rep_file.read_text(encoding="utf-8")

# Гарантируем наличие Path и BASE в начале файла
if "from pathlib import Path" not in code:
    code = "from pathlib import Path\n" + code

if "BASE = Path(" not in code:
    base_def = 'BASE = Path("/data/data/com.termux/files/home/AntiVavilon")\n'
    # Вставляем сразу после импортов
    code = base_def + code

rep_file.write_text(code, encoding="utf-8")
print("[✓] daily_reporter.py обновлен: BASE и Path заданы корректно.")
