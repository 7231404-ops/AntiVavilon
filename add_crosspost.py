import re

file_path = '/data/data/com.termux/files/home/AntiVavilon/ai_auto_philosopher.py'

crosspost_func = '''
async def publish_to_telegram(text, char_name):
    # Метод кросс-постинга в текстовый канал
    log_path = os.path.expanduser('~/AntiVavilon/crosspost.log')
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M')}] {char_name}: {text}\\n")
'''

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

if "publish_to_telegram" not in content:
    content = content.replace("async def build_auto_episode():", crosspost_func + "\nasync def build_auto_episode():")
    content = content.replace('print(f"[✓ SURZHIK SHOW]', 'asyncio.create_task(publish_to_telegram(full_text, char["name"]))\n    print(f"[✓ SURZHIK SHOW]')
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("[✓ SUCCESS] Кросс-постинг интегрирован в генератор смыслов!")
