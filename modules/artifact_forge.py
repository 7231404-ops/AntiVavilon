#!/usr/bin/env python3
"""
A18 ARTIFACT FORGE (0+0=1)
Генератор суверенных автономных веб-артефактов с фиксацией в кассе.
"""
import os
import sys
import uuid
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"
OUTPUT_DIR = BASE_DIR / "static" / "artifacts"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def generate_html(title, heading, description, price, contact_info, bukvica="Азъ"):
    """
    Генерация монолитного артефакта: чистый HTML5, инлайновые стили, 0 внешних зависимостей.
    """
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        :root {{
            --bg: #0b0f19;
            --surface: #151c2e;
            --accent: #d4af37;
            --text: #f3f4f6;
            --muted: #9ca3af;
            --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background: var(--bg);
            color: var(--text);
            font-family: var(--font);
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 1.5rem;
        }}
        .card {{
            background: var(--surface);
            border: 1px solid rgba(212, 175, 55, 0.2);
            border-radius: 12px;
            max-width: 560px;
            width: 100%;
            padding: 2.5rem;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
            position: relative;
            overflow: hidden;
        }}
        .bukvica-watermark {{
            position: absolute;
            top: -15px;
            right: 15px;
            font-size: 5rem;
            font-weight: bold;
            color: rgba(212, 175, 55, 0.07);
            user-select: none;
        }}
        .badge {{
            display: inline-block;
            background: rgba(212, 175, 55, 0.15);
            color: var(--accent);
            padding: 0.25rem 0.75rem;
            border-radius: 6px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 1.25rem;
            letter-spacing: 0.05em;
        }}
        h1 {{
            font-size: 2rem;
            line-height: 1.2;
            margin-bottom: 1rem;
            color: #ffffff;
        }}
        p {{
            color: var(--muted);
            line-height: 1.6;
            margin-bottom: 2rem;
            font-size: 1.05rem;
        }}
        .deal-box {{
            background: rgba(0,0,0,0.25);
            border-left: 3px solid var(--accent);
            padding: 1.25rem;
            border-radius: 4px;
            margin-bottom: 2rem;
        }}
        .price {{
            font-size: 1.75rem;
            font-weight: bold;
            color: var(--accent);
            margin-bottom: 0.25rem;
        }}
        .cta-btn {{
            display: block;
            width: 100%;
            text-align: center;
            background: var(--accent);
            color: #000;
            font-weight: 700;
            padding: 1rem;
            border-radius: 8px;
            text-decoration: none;
            transition: opacity 0.2s ease;
            font-size: 1.1rem;
        }}
        .cta-btn:hover {{ opacity: 0.9; }}
        .footer {{
            margin-top: 1.5rem;
            text-align: center;
            font-size: 0.75rem;
            color: var(--muted);
        }}
    </style>
</head>
<body>
    <div class="card">
        <div class="bukvica-watermark">{bukvica}</div>
        <div class="badge">АРТЕФАКТ СУВЕРЕННОГО УЗЛА</div>
        <h1>{heading}</h1>
        <p>{description}</p>
        <div class="deal-box">
            <div class="price">{price} ₸</div>
            <div style="font-size: 0.9rem; color: var(--muted);">Прямой расчет без посредников</div>
        </div>
        <a href="{contact_info}" class="cta-btn">Оформить Заказ</a>
        <div class="footer">
            Код скомпилирован автономно • Принцип 0+0=1 • AntiVavilon Engine
        </div>
    </div>
</body>
</html>"""

def forge_artifact(title, heading, description, price, contact_info, status="PAID", bukvica="Азъ"):
    artifact_id = f"art_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    html_content = generate_html(title, heading, description, price, contact_info, bukvica)
    
    file_path = OUTPUT_DIR / f"{artifact_id}.html"
    file_path.write_text(html_content, encoding="utf-8")
    
    # Регистрация в реестре кассы antivavilon.db
    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS commercial_artifacts (
                    id TEXT PRIMARY KEY,
                    title TEXT,
                    price REAL,
                    status TEXT,
                    created_at TEXT
                )
            """)
            cur.execute("""
                INSERT INTO commercial_artifacts (id, title, price, status, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (artifact_id, heading, price, status, datetime.now().isoformat()))
            conn.commit()

    return artifact_id, file_path

if __name__ == "__main__":
    # Тестовая выплавка коммерческого артефакта
    aid, fpath = forge_artifact(
        title="Суверенный Цифровой Узел",
        heading="Автономная Инфраструктура A18",
        description="Полный отказ от облачных подписок и чужих конструкторов. Локальный сервер на вашей стороне.",
        price=15000,
        contact_info="https://t.me/your_contact",
        status="PAID",
        bukvica="Вѣди"
    )
    print(f"FORGE_SUCCESS: ID={aid}")
    print(f"PATH={fpath}")
