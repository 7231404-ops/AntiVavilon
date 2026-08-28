# -*- coding: utf-8 -*-
"""
Проект: ИСТОК-ЛОЯЛЬНОСТЬ (Версия 2.0 - Премиум)
Алгоритм: 0 + 0 = 1 (Создание ценности из идеи)
"""

import urllib.parse
import os

def create_premium_card():
    # Данные клиента (легко заменить на Toembaeva при необходимости)
    brand_name = "ИП АЛМАТОВ АО" 
    phone = "77071234567"  # Сюда впишем реальный номер после согласия
    welcome_text = "Привет! Хочу получить скидку постоянного гостя в ИП АЛМАТОВ!"
    
    # Генерация ссылки связи
    encoded_text = urllib.parse.quote(welcome_text)
    link = f"https://wa.me/{phone}?text={encoded_text}"
    qr_api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=350x350&data={urllib.parse.quote(link)}"

    html_content = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Клуб привилегий - {brand_name}</title>
        <style>
            * {{ box-sizing: border-box; margin: 0; padding: 0; }}
            body {{
                font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                padding: 20px;
            }}
            .card {{
                background: #ffffff;
                border-radius: 24px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.3);
                padding: 40px 30px;
                text-align: center;
                max-width: 400px;
                width: 100%;
                border: 2px solid #e0e0e0;
            }}
            .brand-badge {{
                background: #203a43;
                color: #fff;
                display: inline-block;
                padding: 8px 18px;
                border-radius: 50px;
                font-size: 14px;
                font-weight: bold;
                text-transform: uppercase;
                letter-spacing: 1px;
                margin-bottom: 20px;
            }}
            h1 {{
                color: #1a1a1a;
                font-size: 26px;
                margin-bottom: 10px;
                font-weight: 800;
            }}
            .subtitle {{
                color: #666;
                font-size: 15px;
                line-height: 1.5;
                margin-bottom: 25px;
            }}
            .qr-container {{
                background: #f9f9f9;
                border: 1px dashed #ccc;
                border-radius: 16px;
                padding: 20px;
                display: inline-block;
                margin-bottom: 25px;
            }}
            .qr-image {{
                display: block;
                max-width: 250px;
                height: auto;
            }}
            .instruction {{
                background: #f0f7f4;
                border-left: 4px solid #2ecc71;
                padding: 12px;
                border-radius: 0 8px 8px 0;
                font-size: 13px;
                color: #27ae60;
                font-weight: 600;
                margin-bottom: 15px;
                text-align: left;
            }}
            .footer-text {{
                font-size: 11px;
                color: #aaa;
                margin-top: 10px;
            }}
        </style>
    </head>
    <body>
        <div class="card">
            <div class="brand-badge">{brand_name}</div>
            <h1>Клуб любимых гостей</h1>
            <p class="subtitle">Сканируйте QR-код вашей камерой и получите персональный бонус на баланс при следующей покупке!</p>
            
            <div class="qr-container">
                <img class="qr-image" src="{qr_api_url}" alt="QR-код лояльности">
            </div>

            <div class="instruction">
                💡 Шаг 1: Наведите камеру телефона на QR<br>
                💡 Шаг 2: Отправьте готовое сообщение в чат<br>
                💡 Шаг 3: Получите скидку у кассира
            </div>
            
            <p class="footer-text">Система автономной лояльности • AntiVavilon Tech</p>
        </div>
    </body>
    </html>
    """
    
    file_path = os.path.expanduser("~/AntiVavilon/loyalty_qr.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"[+] Премиум-макет успешно сгенерирован и сохранен по пути: {file_path}")

if __name__ == "__main__":
    create_premium_card()
