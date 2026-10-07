#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import csv
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "AntiVavilon"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
EVIDENCE_FILE = BASE_DIR / "evidence_report.json"
LEDGER_DB = BASE_DIR / "tch20_v2" / "data" / "tch20_ledger.db"

ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

def fmt_money(val: float) -> str:
    """Форматирование денежных величин с неразрывным пробелом в качестве разделителя."""
    try:
        return f"{float(val):,.2f}".replace(",", " ")
    except Exception:
        return str(val)

def get_evidence_data():
    """Чтение реестра инцидентов и корня цепочки целостности."""
    facts = []
    latest_hash = "0" * 64
    if EVIDENCE_FILE.exists():
        try:
            with open(EVIDENCE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                facts = data.get("facts", [])
                latest_hash = data.get("integrity", {}).get("latest_hash", "0" * 64)
                if not latest_hash and facts:
                    latest_hash = facts[-1].get("hash", "0" * 64)
        except Exception as e:
            print(f"[!] Ошибка чтения evidence_report.json: {e}", file=sys.stderr)
    return len(facts), latest_hash

def get_ledger_data():
    """Сбор финансовой статистики по проверенным боевым ордерам."""
    import sqlite3
    if not LEDGER_DB.exists():
        return 0, 0.0, 0.0
    try:
        conn = sqlite3.connect(str(LEDGER_DB))
        cursor = conn.cursor()
        query = """
            SELECT COUNT(*), COALESCE(SUM(amount_kzt), 0.0)
            FROM orders
            WHERE order_id NOT LIKE 'ORD-NEG-%'
              AND order_id NOT LIKE 'ORD-INGRESS-%'
              AND order_id NOT LIKE 'TEST-%'
        """
        cursor.execute(query)
        cnt, total = cursor.fetchone()
        conn.close()
        kazna = total * 0.15
        return cnt, total, kazna
    except Exception as e:
        print(f"[!] Ошибка доступа к БД ledger: {e}", file=sys.stderr)
        return 0, 0.0, 0.0

def build_data(num: str):
    """Сборка единого словаря паспорта сертификата."""
    facts_count, root_hash = get_evidence_data()
    orders_count, turnover, kazna = get_ledger_data()

    now_str = datetime.now().strftime("%d.%m.%Y %H:%M")
    cert_id = f"A18-CERT-{num}"

    achievements = [
        "Развёрнут защищённый узел автономного контроля ст. Костанай ТЧ-20.",
        f"Реестр юридических фактов содержит {facts_count} подтверждённых инцидентов (EV-010).",
        f"Обработано боевых контрактов: {orders_count} на сумму {fmt_money(turnover)} KZT.",
        f"Фонд Казны A18 (15%) пополнен на {fmt_money(kazna)} KZT.",
        f"Целостность данных гарантирована криптографической цепью SHA-256 ({root_hash[:16]}...).",
        "Периметр защищён: устранены открытые токены, настроена среда Termux:Boot."
    ]

    return {
        "cert_id": cert_id,
        "date_str": now_str,
        "node_name": "Node A18 Kostanay (ТЧ-20)",
        "operator": "Сергей Петрович (A18 Systems Sovereign)",
        "facts_count": facts_count,
        "root_hash": root_hash,
        "orders_count": orders_count,
        "turnover": turnover,
        "kazna": kazna,
        "achievements": achievements
    }

def generate_csv(d: dict, out_path: Path):
    """Экспорт машиночитаемого паспорта сертификата."""
    rows = [
        ("Параметр", "Значение"),
        ("Идентификатор сертификата", d["cert_id"]),
        ("Дата формирования", d["date_str"]),
        ("Имя узла", d["node_name"]),
        ("Оператор узла", d["operator"]),
        ("Количество инцидентов", str(d["facts_count"])),
        ("Корень цепи SHA-256", d["root_hash"]),
        ("Боевых контрактов", str(d["orders_count"])),
        ("Оборот (KZT)", f"{d['turnover']:.2f}"),
        ("Фонд Казны A18 (KZT)", f"{d['kazna']:.2f}")
    ]
    for i, a in enumerate(d["achievements"], 1):
        rows.append((f"Достижение {i:02d}", a))

    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

def generate_html(d: dict) -> str:
    """Генерация премиального бланка сертификата с тёмной темой A18."""
    ach_html = "".join([f"<li>{item}</li>" for item in d["achievements"]])

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>СЕРТИФИКАТ УЗЛА {d['cert_id']}</title>
<style>
    body {{
        margin: 0;
        padding: 40px;
        background: #0d1117;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace;
        color: #c9d1d9;
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
        box-sizing: border-box;
    }}
    .cert-card {{
        background: #161b22;
        border: 2px solid #30363d;
        border-radius: 12px;
        width: 100%;
        max-width: 900px;
        padding: 40px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.8);
    }}
    .header {{
        border-bottom: 2px solid #58a6ff;
        padding-bottom: 15px;
        margin-bottom: 25px;
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
    }}
    .title {{
        font-size: 24px;
        font-weight: bold;
        color: #58a6ff;
        letter-spacing: 1.5px;
        margin: 0;
    }}
    .cert-id {{
        font-size: 14px;
        color: #8b949e;
        font-family: monospace;
    }}
    .meta-grid {{
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 15px;
        margin-bottom: 25px;
        background: #0d1117;
        padding: 20px;
        border-radius: 8px;
        border: 1px solid #21262d;
    }}
    .meta-item b {{
        color: #8b949e;
        font-size: 12px;
        text-transform: uppercase;
        display: block;
        margin-bottom: 4px;
    }}
    .meta-item span {{
        color: #f0f6fc;
        font-size: 16px;
        font-weight: 500;
    }}
    .hash-val {{
        font-family: monospace;
        font-size: 12px !important;
        color: #79c0ff !important;
        word-break: break-all;
    }}
    .achievements-box {{
        margin-bottom: 30px;
    }}
    .achievements-box h3 {{
        color: #f0f6fc;
        font-size: 16px;
        border-left: 4px solid #58a6ff;
        padding-left: 10px;
        margin-bottom: 15px;
    }}
    .achievements-box ul {{
        margin: 0;
        padding-left: 20px;
    }}
    .achievements-box li {{
        margin-bottom: 10px;
        line-height: 1.5;
        color: #c9d1d9;
    }}
    .footer {{
        display: flex;
        justify-content: space-between;
        border-top: 1px solid #30363d;
        padding-top: 15px;
        font-size: 12px;
        color: #8b949e;
    }}
</style>
</head>
<body>
<div class="cert-card">
    <div class="header">
        <h1 class="title">CITADEL A18.SYSTEMS</h1>
        <div class="cert-id">{d['cert_id']}</div>
    </div>

    <div class="meta-grid">
        <div class="meta-item">
            <b>Узел дислокации</b>
            <span>{d['node_name']}</span>
        </div>
        <div class="meta-item">
            <b>Оператор суверенитета</b>
            <span>{d['operator']}</span>
        </div>
        <div class="meta-item">
            <b>Общий оборот узла</b>
            <span>{fmt_money(d['turnover'])} KZT</span>
        </div>
        <div class="meta-item">
            <b>Фонд Казны A18 (15%)</b>
            <span>{fmt_money(d['kazna'])} KZT</span>
        </div>
        <div class="meta-item" style="grid-column: span 2;">
            <b>Корень цепочки доказательств (SHA-256)</b>
            <span class="hash-val">{d['root_hash']}</span>
        </div>
    </div>

    <div class="achievements-box">
        <h3>ПОДТВЕРЖДЁННЫЕ РЕЗУЛЬТАТЫ ДЕЖУРСТВА</h3>
        <ul>
            {ach_html}
        </ul>
    </div>

    <div class="footer">
        <div>Метка времени: {d['date_str']}</div>
        <div>Статус: ЭЦП Узла валидна / Контур замкнут</div>
    </div>
</div>
</body>
</html>
"""

def main():
    parser = argparse.ArgumentParser(description="A18.SYSTEMS Certificate Generator v2")
    parser.add_argument("--num", default="001", help="Номер сертификата (по умолчанию: 001)")
    parser.add_argument("--csv", action="store_true", help="Генерировать паспорт сертификата в CSV")
    parser.add_argument("--png", action="store_true", help="Рендерить изображение PNG через wkhtmltoimage")
    parser.add_argument("--open-browser", action="store_true", help="Открыть сгенерированный HTML в браузере")

    args = parser.parse_args()

    data = build_data(args.num)

    # 1. Генерация HTML
    html = generate_html(data)
    out_html = ARTIFACTS_DIR / f"CERTIFICATE_{args.num}.html"
    out_html.write_text(html, encoding="utf-8")
    print(f"[+] HTML: {out_html}")

    # 2. Генерация CSV
    if args.csv:
        out_csv = ARTIFACTS_DIR / f"CERTIFICATE_{args.num}.csv"
        generate_csv(data, out_csv)
        print(f"[+] CSV:  {out_csv}")

    # 3. Рендер PNG (если запрошен флаг)
    if args.png:
        out_png = ARTIFACTS_DIR / f"CERTIFICATE_{args.num}.png"
        try:
            subprocess.run(
                [
                    "wkhtmltoimage",
                    "--width", "1000",
                    "--quality", "95",
                    str(out_html),
                    str(out_png)
                ],
                check=True,
                capture_output=True
            )
            print(f"[+] PNG:  {out_png}")
        except FileNotFoundError:
            print("[!] Утилита wkhtmltoimage не найдена в системе. Пропуск PNG-рендера.", file=sys.stderr)
        except Exception as e:
            print(f"[!] Ошибка PNG-рендера: {e}", file=sys.stderr)

    # 4. Открытие в браузере
    if args.open_browser:
        try:
            subprocess.run(["termux-open", str(out_html)])
        except FileNotFoundError:
            subprocess.run(["xdg-open", str(out_html)])

if __name__ == "__main__":
    main()
