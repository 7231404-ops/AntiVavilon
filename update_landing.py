import os

server_path = os.path.expanduser('~/AntiVavilon/web3d_server.py')

new_html = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AntiVavilon Box — Автономный AI-Сервер</title>
    <style>
        body { background: #0f172a; color: #f8fafc; font-family: system-ui, sans-serif; padding: 20px; line-height: 1.5; }
        .card { max-width: 500px; margin: 0 auto; background: #1e293b; border-radius: 12px; padding: 24px; border: 1px solid #334155; }
        h1 { color: #38bdf8; font-size: 24px; margin-top: 0; }
        .price { font-size: 32px; font-weight: bold; color: #4ade80; margin: 16px 0; }
        .badge { background: #0369a1; color: #fff; padding: 4px 8px; border-radius: 4px; font-size: 12px; }
        ul { padding-left: 20px; color: #cbd5e1; }
        li { margin-bottom: 8px; }
        input, button { width: 100%; padding: 12px; margin-top: 10px; border-radius: 6px; border: none; box-sizing: border-box; }
        input { background: #0f172a; color: #fff; border: 1px solid #475569; }
        button { background: #22c55e; color: #fff; font-weight: bold; cursor: pointer; font-size: 16px; }
        button:hover { background: #16a34a; }
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">РЕВОЛЮЦИЯ В АВТОМАТИЗАЦИИ</span>
        <h1>AntiVavilon Box</h1>
        <p>Персональный AI-сервер на вашем смартфоне. Забудьте про абонентскую плату за CRM, Make, Zapier и сторонние туннели.</p>
        
        <ul>
            <li>⚡ <b>0$ в месяц:</b> Работает на Android (Termux)</li>
            <li>🤖 <b>Auto-Sales Engine:</b> Авто-прогрев и квалификация 24/7</li>
            <li>🔒 <b>100% Приватность:</b> Ваша БД на вашем устройстве</li>
            <li>🔄 <b>Самовосстановление:</b> Устойчивость к вылетам памяти</li>
        </ul>

        <div class="price">от 35 000 ₸</div>

        <form action="/submit" method="POST">
            <input type="text" name="name" placeholder="Ваше Имя" required>
            <input type="tel" name="phone" placeholder="Ваш WhatsApp / Телефон" required>
            <button type="submit">Заказать AntiVavilon Box</button>
        </form>
    </div>
</body>
</html>
'''

# Создаем простую замену HTML внутри сервера
with open(server_path, 'r', encoding='utf-8') as f:
    code = f.read()

# Если на сервере есть отдаче HTML-строки, обновляем её
with open(os.path.expanduser('~/AntiVavilon/index.html'), 'w', encoding='utf-8') as f:
    f.write(new_html)

print("✅ Продающий лендинг AntiVavilon Box создан в ~/AntiVavilon/index.html!")
