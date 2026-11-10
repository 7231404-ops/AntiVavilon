from pathlib import Path
import re

rep_file = Path("/data/data/com.termux/files/home/AntiVavilon/scripts/daily_reporter.py")
lines = rep_file.read_text(encoding="utf-8").splitlines()

# Убираем ошибочно вставленные верхние строки
clean_lines = [l for l in lines if not l.startswith("BASE = Path(") and l != "from pathlib import Path"]

header = [
    "#!/usr/bin/env python3",
    "# -*- coding: utf-8 -*-",
    "import os, sys, time, json, html, sqlite3, subprocess",
    "import urllib.request, urllib.parse",
    "from pathlib import Path",
    'BASE = Path("/data/data/com.termux/files/home/AntiVavilon")'
]

# Удаляем старые шебанги/импорты из начала, если они дублируются
while clean_lines and (clean_lines[0].startswith("#!") or "coding:" in clean_lines[0] or clean_lines[0].strip() == ""):
    clean_lines.pop(0)

new_content = "\n".join(header) + "\n" + "\n".join(clean_lines) + "\n"
rep_file.write_text(new_content, encoding="utf-8")
print("[✓] daily_reporter.py полностью выровнен.")
