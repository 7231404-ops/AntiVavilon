import os
import subprocess
import time

def check_and_revive():
    # Проверяем, запущен ли бот
    try:
        output = subprocess.check_output(["ps", "aux"]).decode("utf-8")
        if "a18_sales_bot.py" in output:
            print("🟢 Контур A18 под наблюдением. Статус: Стабилен.")
            return True
    except Exception:
        pass

    # Если процесса нет — поднимаем с колена
    print("⚠️ Обнаружен разрыв контура! Экстренный перезапуск...")
    log_path = "app/server.log"
    subprocess.Popen(
        f"nohup python3 app/a18_sales_bot.py > {log_path} 2>&1 &",
        shell=True
    )
    print("⚡ Ядро управления успешно реанимировано.")

if __name__ == "__main__":
    check_and_revive()
