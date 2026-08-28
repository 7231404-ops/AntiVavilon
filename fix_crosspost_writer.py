import os

file_path = os.path.expanduser('~/AntiVavilon/ai_auto_philosopher.py')

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Вшиваем гарантированную запись текста в crosspost.log перед генерацией TTS
crosspost_snippet = '''
    # [A18 CROSSPOST WRITER]
    log_path = os.path.expanduser('~/AntiVavilon/crosspost.log')
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {char['name']}: {full_text}\\n")
'''

if "[A18 CROSSPOST WRITER]" not in content:
    content = content.replace('print(f"[🧠', crosspost_snippet + '\n    print(f"[🧠')
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("[✓ SUCCESS] Запись лога кросс-постинга привязана к выходу эссе.")
else:
    print("[!] Запись уже интегрирована.")
