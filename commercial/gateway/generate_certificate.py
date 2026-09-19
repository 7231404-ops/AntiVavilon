#!/usr/bin/env python3
"""
A18 EXTENDED CERTIFICATE & PASSPORT GENERATOR (SVG / VECTOR ENGINE)
"""
import sys
import sqlite3
from pathlib import Path

# Подключаем ядро расчетов матрицы
BASE_DIR = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE_DIR / "commercial" / "gateway"))
import matrix_core

def generate_extended_svg(order_id: int) -> Path:
    db_path = BASE_DIR / "antivavilon.db"
    
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        order = cur.execute("SELECT * FROM commercial_artifacts WHERE id = ?", (order_id,)).fetchone()
        
    if not order:
        raise ValueError(f"Ордер #{order_id} не найден в базе.")
        
    client_name = order["client"]
    price = order["price"]
    seal = order["seal"]
    
    # Определяем тариф на основе цены
    tariff_title = "РОДОВАЯ ГРАМОТА И ПЕЧАТЬ"
    for code, data in matrix_core.TARIFF_MATRIX.items():
        if data["price"] == price:
            tariff_title = data["title"].upper()
            break
            
    # Вычисляем славянскую меру имени
    slavic_data = matrix_core.calculate_name_measure(client_name)
    
    out_dir = BASE_DIR / "data" / "certificates"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"sovereign_cert_{order_id}.svg"
    
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 650" width="100%" height="100%">
  <defs>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#bf953f" />
      <stop offset="50%" stop-color="#fcf6ba" />
      <stop offset="100%" stop-color="#aa771c" />
    </linearGradient>
    <linearGradient id="darkBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0a0d12" />
      <stop offset="100%" stop-color="#161b22" />
    </linearGradient>
  </defs>

  <!-- Фон -->
  <rect width="900" height="650" fill="url(#darkBg)" rx="16"/>

  <!-- Золотая рамка -->
  <rect x="25" y="25" width="850" height="600" fill="none" stroke="url(#goldGrad)" stroke-width="3" rx="12"/>
  <rect x="35" y="35" width="830" height="580" fill="none" stroke="#30363d" stroke-width="1" rx="8"/>

  <!-- Заголовок -->
  <text x="450" y="90" font-family="monospace" font-size="26" fill="url(#goldGrad)" text-anchor="middle" font-weight="bold" letter-spacing="2">СУВЕРЕННЫЙ АКТ ВЕРИФИКАЦИИ A18</text>
  <text x="450" y="125" font-family="monospace" font-size="14" fill="#58a6ff" text-anchor="middle" letter-spacing="1">{tariff_title}</text>
  <line x1="80" y1="150" x2="820" y2="150" stroke="url(#goldGrad)" stroke-width="1.5"/>

  <!-- Основные параметры субъекта -->
  <text x="90" y="210" font-family="monospace" font-size="18" fill="#8b949e">Держатель Грамоты:</text>
  <text x="320" y="210" font-family="monospace" font-size="20" fill="#ffffff" font-weight="bold">{client_name}</text>

  <text x="90" y="260" font-family="monospace" font-size="18" fill="#8b949e">Номинал фиксации:</text>
  <text x="320" y="260" font-family="monospace" font-size="20" fill="#3fb950" font-weight="bold">{price} KZT (Оплачено)</text>

  <text x="90" y="310" font-family="monospace" font-size="18" fill="#8b949e">Мера по Буквице:</text>
  <text x="320" y="310" font-family="monospace" font-size="18" fill="#d29922">{slavic_data['measure']} [{slavic_data['breakdown']}]</text>

  <text x="90" y="360" font-family="monospace" font-size="18" fill="#8b949e">Родовой Архетип:</text>
  <text x="320" y="360" font-family="monospace" font-size="18" fill="#79c0ff">{slavic_data['archetype']} | Матрица 0+0=1</text>

  <text x="90" y="410" font-family="monospace" font-size="18" fill="#8b949e">Крипто-пломба:</text>
  <text x="320" y="410" font-family="monospace" font-size="16" fill="#f0883e">{seal}</text>

  <!-- Блок печати кассы -->
  <g transform="translate(620, 440)">
    <circle cx="90" cy="70" r="65" fill="none" stroke="url(#goldGrad)" stroke-width="2.5" stroke-dasharray="6,4"/>
    <circle cx="90" cy="70" r="55" fill="none" stroke="#238636" stroke-width="1.5"/>
    <text x="90" y="65" font-family="monospace" font-size="14" fill="#3fb950" text-anchor="middle" font-weight="bold">КАЗНА A18</text>
    <text x="90" y="85" font-family="monospace" font-size="11" fill="#3fb950" text-anchor="middle">ЗАПЕЧАТАНО</text>
    <text x="90" y="102" font-family="monospace" font-size="9" fill="#8b949e" text-anchor="middle">KOSTANAY</text>
  </g>

  <!-- Подвал документа -->
  <line x1="80" y1="560" x2="820" y2="560" stroke="#30363d" stroke-width="1"/>
  <text x="450" y="590" font-family="monospace" font-size="12" fill="#8b949e" text-anchor="middle">
    Автономный узел Kostanay Core • Логика самоорганизации 0+0=1 • Защищено реестром SQLite WAL
  </text>
</svg>"""

    out_file.write_text(svg, encoding="utf-8")
    print(f"[✔] Расширенный сертификат сгенерирован: {out_file}")
    return out_file

if __name__ == "__main__":
    oid = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    generate_extended_svg(oid)
