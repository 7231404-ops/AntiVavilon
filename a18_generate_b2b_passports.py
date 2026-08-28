# -*- coding: utf-8 -*-
import os
from a18_bukvica_weight import BUKVICA_NUMS

targets = [
    {"name": "АО КТЖ - Грузовые перевозки (ЦУП)", "filename": "passport_ktj.html", "sector": "Железнодорожная Логистика"},
    {"name": "ТОО СарыаркаАвтоПром", "filename": "passport_saryarka.html", "sector": "Машиностроение & Автопром"},
    {"name": "ТОО Костанайский Мелькомбинат", "filename": "passport_melkombinat.html", "sector": "Пищевая Промышленность"}
]

os.makedirs("public_passports", exist_ok=True)

for t in targets:
    clean = t["name"].lower().replace(" ", "")
    weight = sum(BUKVICA_NUMS.get(ch, 1) for ch in clean)
    root = weight
    while root > 9:
        root = sum(int(d) for d in str(root))

    html = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Паспорт Безопасности // {t['name']}</title>
        <style>
            body {{ background: #0d1117; color: #c9d1d9; font-family: sans-serif; padding: 40px; }}
            .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 10px; padding: 30px; max-width: 800px; margin: auto; }}
            h1 {{ color: #58a6ff; font-size: 24px; }}
            .accent {{ color: #3fb950; font-weight: bold; }}
            .tag {{ background: #21262d; border: 1px solid #8b949e; padding: 5px 10px; border-radius: 5px; font-size: 14px; display: inline-block; margin-bottom: 20px; }}
        </style>
    </head>
    <body>
        <div class="card">
            <div class="tag">ПЛАТФОРМА A18 AUDIT GROWTH OS</div>
            <h1>🏛️ ИНТЕРАКТИВНЫЙ ПАСПОРТ БЕЗОПАСНОСТИ</h1>
            <h2>Предприятие: <span class="accent">{t['name']}</span></h2>
            <p>Отраслевой сектор: <b>{t['sector']}</b></p>
            <hr style="border-color: #30363d;">
            <h3>📊 Сакрально-Цифровой Профиль (Буквица):</h3>
            <ul>
                <li>Абсолютный матричный вес: <b>{weight}</b></li>
                <li>Коренной Индекс Лада (0+0=1): <b class="accent">{root}</b></li>
                <li>Резонанс Монетизации: <b>{"ВЫСОКИЙ (🟢)" if root in [1,3,7,9] else "КАЛИБРОВКА (🟡)"}</b></li>
            </ul>
            <hr style="border-color: #30363d;">
            <h3>🛡️ Рекомендованные контуры платформы:</h3>
            <p>1. Автоматический контроль простоев и потерь ГСМ.</p>
            <p>2. Фотоштамп доказательств с криптографическим хэшем SHA-256.</p>
            <p>3. Синхронизация данных по суверенному Mesh-протоколу.</p>
            <br>
            <p style="color: #8b949e; font-size: 12px;">Сформировано автоматически системой A18 // Автор: Сергей Петрович</p>
        </div>
    </body>
    </html>
    """
    with open(f"public_passports/{t['filename']}", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"🟢 Паспорт создан: public_passports/{t['filename']}")
