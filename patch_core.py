import sys

file_path = "/data/data/com.termux/files/home/AntiVavilon/telegram_core.py"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Добавляем импорт моста
import_line = "from network_nodes_bridge import network_status_text\n"
if "from network_nodes_bridge" not in content:
    content = content.replace("from today_bridge import today_report_text", "from today_bridge import today_report_text\n" + import_line)

# 2. Модернизируем обработчик /status
target_str = 'elif text in ["📊 Статус A18", "📊 Аудит Статуса (0+0=1)", "/status"]:'
new_code = '''elif text in ["📊 Статус A18", "📊 Аудит Статуса (0+0=1)", "/status", "/nodes"]:
        net_info = network_status_text()
        bot.send_message(message.chat.id, net_info, parse_mode="Markdown")'''

if target_str in content and "network_status_text()" not in content:
    content = content.replace(target_str, new_code)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("✅ Модуль network_nodes_bridge успешно встроен в telegram_core.py!")
else:
    print("⚠️ Точка патча не найдена или код уже встроен.")
