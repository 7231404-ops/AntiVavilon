import os
import re

settle_file = os.path.expanduser('~/AntiVavilon/auto_settle.py')

with open(settle_file, 'r', encoding='utf-8') as f:
    code = f.read()

# Подставляем проверку: если отправка по ID падает, пишем лог локально без фатальной ошибки
old_code = "MY_CHAT_ID = 582450550"
new_code = "MY_CHAT_ID = None  # Выключено до первого прямого сообщения от пользователя"

if old_code in code:
    code = code.replace(old_code, new_code)
    with open(settle_file, 'w', encoding='utf-8') as f:
        f.write(code)
    print("✅ auto_settle.py пропатчен!")
