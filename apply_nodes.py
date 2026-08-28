import re

file_path = "/data/data/com.termux/files/home/AntiVavilon/telegram_core.py"

with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Добавляем импорт, если его нет
if "from network_nodes_bridge import network_status_text" not in code:
    code = code.replace(
        "from today_bridge import today_report_text",
        "from today_bridge import today_report_text\nfrom network_nodes_bridge import network_status_text"
    )

# 2. Ищем место вызова /status и добавляем вывод сети
pattern = r'(elif text in \["📊 Статус A18".*?:)'
replacement = r'\1\n        try:\n            bot.send_message(message.chat.id, network_status_text(), parse_mode="Markdown")\n        except Exception as e:\n            pass'

if "network_status_text()" not in code:
    code = re.sub(pattern, replacement, code)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(code)
    print("✅ ПРЯМАЯ ИНТЕГРАЦИЯ ВЫПОЛНЕНА")
else:
    print("ℹ️ Код уже встроен.")
