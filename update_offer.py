import os

engine_path = os.path.expanduser('~/AntiVavilon/a24_autosales_engine.py')

old_text = 'Ваша заявка на AntiVavilon успешно принята.'
new_text = '''Ваша заявка принята! 🚀

Чтобы забронировать решение по фиксированной цене и получить разбор вашей задачи:
1. Ответьте "ДА" в этом чате.
2. Или выберите удобное время для короткого созвона.

Оффер действителен 24 часа.'''

if os.path.exists(engine_path):
    with open(engine_path, 'r', encoding='utf-8') as f:
        code = f.read()
    if 'Ваша заявка на AntiVavilon' in code:
        code = code.replace(old_text, new_text)
        with open(engine_path, 'w', encoding='utf-8') as f:
            f.write(code)
        print("✅ Оффер в a24_autosales_engine.py успешно заточен под быстрые конверсии!")
    else:
        print("ℹ️ Текст оффера уже обновлен или отличается от шаблона.")
