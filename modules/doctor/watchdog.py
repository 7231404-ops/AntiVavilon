import sys
import os
# Перенаправление логики на обновленный src/orchestrator
sys.path.append(os.path.abspath('src'))
try:
    import orchestrator
    print("[OK] Мост watchdog.py -> orchestrator.py активен.")
except Exception as e:
    print(f"[ERR] Ошибка инициализации оркестратора: {e}")
