file_path = "/data/data/com.termux/files/home/AntiVavilon/telegram_core.py"
with open(file_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Добавляем прямой импорт клавиатуры в самое начало после aiogram
new_lines = []
imported = False
for line in lines:
    new_lines.append(line)
    if "from aiogram" in line and not imported:
        new_lines.append("from aiogram.types import ReplyKeyboardMarkup, KeyboardButton\n")
        imported = True

if not imported:
    new_lines.insert(0, "from aiogram.types import ReplyKeyboardMarkup, KeyboardButton\n")

with open(file_path, "w", encoding="utf-8") as f:
    f.writelines(new_lines)

print("Импорты успешно исправлены.")
