#!/usr/bin/env python3
import os
import sys
import subprocess

# 1. Загрузка окружения
env_path = os.path.expanduser('~/.env')
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                os.environ[k] = v.strip('"\'')

TEMPLATE_HEADER = """#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---
"""

def create_self_script(script_name, core_logic_bash):
    scripts_dir = os.path.expanduser('~/AntiVavilon/scripts/generated')
    os.makedirs(scripts_dir, exist_ok=True)
    
    full_path = os.path.join(scripts_dir, script_name)
    
    full_code = TEMPLATE_HEADER + "\n" + core_logic_bash + "\n\nexit 0\n"
    
    with open(full_path, 'w') as f:
        f.write(full_code)
        
    os.chmod(full_path, 0o755)
    print(f"[AutoCoder] Скрипт {script_name} успешно создан и готов к исполнению.")
    return full_path

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python3 autocoder_core.py <имя_скрипта.sh> <логика_bash>")
        sys.exit(1)
        
    create_self_script(sys.argv[1], sys.argv[2])
