import os

web_dir = os.path.expanduser('~/AntiVavilon/web')
html_path = os.path.join(web_dir, 'index.html')

if os.path.exists(html_path):
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Заменяем кастомные схемы/JS редиректы на прямые локальные пути
    content = content.replace('href="intent://', 'href="/')
    content = content.replace('href="app://', 'href="/')
    
    # Гарантируем открытие JSON паспорта прямо в браузере
    content = content.replace('system_status.json"', 'system_status.json" target="_blank"')
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('✅ Ссылки медиа-артефактов исправлены на прямые HTTP-маршруты!')
