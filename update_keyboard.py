import re

file_path = "/data/data/com.termux/files/home/AntiVavilon/telegram_core.py"
with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

# Проверяем и добавляем импорты типов клавиатуры
if "ReplyKeyboardMarkup" not in code:
    code = code.replace(
        "from aiogram.types import",
        "from aiogram.types import ReplyKeyboardMarkup, KeyboardButton,"
    )

# Создаем разметку кнопок
kb_code = """
main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="/status"), KeyboardButton(text="/report")],
        [KeyboardButton(text="/logs")]
    ],
    resize_keyboard=True
)
"""

if "main_kb =" not in code:
    code = code.replace("dp = Dispatcher()", "dp = Dispatcher()\n" + kb_code)

# Прикрепляем клавиатуру к ответу команды /start
start_pattern = r'(async def (?:cmd_start|start_handler|start)\([^)]*\):[\s\S]*?await \w+\.answer\([^)]+)'
if "reply_markup=main_kb" not in code:
    code = re.sub(
        r'(await message\.answer\([^)]+)\)',
        r'\1, reply_markup=main_kb)',
        code,
        count=1
    )

with open(file_path, "w", encoding="utf-8") as f:
    f.write(code)

print("Клавиатура успешно внедрена.")
