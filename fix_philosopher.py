import os

file_path = os.path.expanduser('~/AntiVavilon/ai_auto_philosopher.py')

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Исправляем возможные синтаксические накладки
content = content.replace('asyncio.create_task(publish_to_telegram(full_text, char["name"]))', 'publish_to_telegram(full_text, char["name"])')
content = content.replace('async def publish_to_telegram', 'def publish_to_telegram')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("[✓ SUCCESS] Генератор смыслов полностью скорректирован.")
