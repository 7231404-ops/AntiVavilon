#!/usr/bin/env python3
import os
import sys
import json
import subprocess

BASE_DIR = os.path.expanduser("~/AntiVavilon")
EXTRACTOR = os.path.join(BASE_DIR, "scripts/clairic_extractor.py")
OFFER_FILE = os.path.join(BASE_DIR, "data/current_offer.json")
OUTPUT_HTML = os.path.join(BASE_DIR, "public_html/index.html")

def build_site(raw_text):
    print("[1/3] Запуск извлечения данных через Workers AI...")
    cmd = [sys.executable, EXTRACTOR, raw_text]
    res = subprocess.run(cmd, capture_output=True, text=True)

    data = None
    if res.stdout.strip():
        try:
            data = json.loads(res.stdout)
        except Exception:
            data = None

    if not isinstance(data, dict):
        print("[!] Workers AI вернул некорректную структуру, используем аварийный профиль.")
        data = {
            "title": "Предложение",
            "subtitle": raw_text[:80],
            "price": "Договорная",
            "bullets": ["Оперативная обработка", "Поддержка 24/7"],
            "contact": "@a18_systems"
        }

    with open(OFFER_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    title = data.get("title", "Предложение")
    price = str(data.get("price", "Уточняйте"))
    subtitle = data.get("subtitle", "")
    bullets = data.get("bullets", [])
    contact = data.get("contact", "@a18_systems")

    print(f"[2/3] Оффер сохранен: {title} ({price})")

    bullets_html = "".join([f"<li>✓ {b}</li>" for b in bullets])

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    :root {{ --primary: #00ff88; --bg: #0b0f19; --card: #161f30; --text: #ffffff; }}
    body {{ margin:0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: var(--bg); color: var(--text); padding: 20px; }}
    .container {{ max-width: 600px; margin: 40px auto; background: var(--card); border: 1px solid #23314d; border-radius: 16px; padding: 32px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
    h1 {{ font-size: 28px; margin-top: 0; color: #fff; line-height: 1.2; }}
    .sub {{ color: #94a3b8; font-size: 16px; margin-bottom: 24px; }}
    .price-box {{ background: rgba(0,255,136,0.1); border: 1px solid var(--primary); padding: 16px 20px; border-radius: 12px; margin: 24px 0; display: flex; justify-content: space-between; align-items: center; }}
    .price-title {{ color: #94a3b8; font-size: 14px; text-transform: uppercase; letter-spacing: 1px; }}
    .price-val {{ font-size: 26px; font-weight: bold; color: var(--primary); }}
    ul {{ list-style: none; padding: 0; margin: 24px 0; }}
    li {{ padding: 10px 0; border-bottom: 1px solid #202b42; color: #cbd5e1; font-size: 15px; }}
    .btn {{ display: block; width: 100%; text-align: center; background: var(--primary); color: #000; text-decoration: none; padding: 16px 0; border-radius: 10px; font-weight: bold; font-size: 18px; margin-top: 24px; transition: 0.2s; }}
    .btn:hover {{ opacity: 0.9; transform: scale(1.01); }}
    .contact {{ text-align: center; color: #64748b; font-size: 14px; margin-top: 16px; }}
  </style>
</head>
<body>
  <div class="container">
    <h1>{title}</h1>
    <div class="sub">{subtitle}</div>
    <div class="price-box">
      <span class="price-title">Стоимость</span>
      <span class="price-val">{price}</span>
    </div>
    <ul>
      {bullets_html}
    </ul>
    <a href="/order?offer={title}&price={price}" class="btn">Оформить заказ</a>
    <div class="contact">Связь: {contact}</div>
  </div>
</body>
</html>
"""

    os.makedirs(os.path.dirname(OUTPUT_HTML), exist_ok=True)
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[3/3] Готово! Лендинг сгенерирован: {OUTPUT_HTML}")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 build_from_text.py 'текст оффера'")
        sys.exit(1)
    build_site(sys.argv[1])
