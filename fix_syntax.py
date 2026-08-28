import re

path = "/data/data/com.termux/files/home/AntiVavilon/telegram_core.py"

with open(path, "r", encoding="utf-8") as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    # Исправляем возможный разрыв блока if/elif
    if 'elif text == "⚠️ Риски ГСМ":' in line:
        # Принудительно выравниваем отступ (4 пробела для блока внутри функции)
        new_lines.append('    elif text == "⚠️ Риски ГСМ":\n')
    else:
        new_lines.append(line)

with open(path, "w", encoding="utf-8") as f:
    f.writelines(new_lines)

print("✅ Синтаксический патч применён!")
