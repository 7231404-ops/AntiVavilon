#!/usr/bin/env python3
"""Ретро-генерация SVG для всех PAID артефактов без изменения БД"""
import sqlite3, os, sys
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
DB = BASE / "antivavilon.db"
CERT_DIR = BASE / "data" / "certificates"
CERT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE / "scripts"))
from render_certificate import make_qr_base64, detect_lan_ip

def render_svg(order_id, client, seal, price, created_at):
    try:
        verify_url = f"http://{detect_lan_ip()}:8090/verify?order=A18-{order_id}"
        qr_b64 = make_qr_base64(verify_url, f"A18-{order_id}")
        qr_block = (
            f'<g transform="translate(595, 195)">'
            f'<rect x="0" y="0" width="140" height="140" fill="#ffffff" stroke="#eab308" stroke-width="1"/>'
            f'<image x="8" y="8" width="124" height="124" xlink:href="data:image/png;base64,{qr_b64}"/>'
            f'<text x="70" y="160" text-anchor="middle" fill="#eab308" font-size="10" font-family="monospace">QR-ВЕРИФИКАЦИЯ</text>'
            f'</g>'
        )
    except Exception as e:
        print(f"[!] QR для A18-{order_id} не сгенерирован: {e}")
        qr_block = ""

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 800 600" width="100%" height="100%">
<defs><linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#0a0a0c"/><stop offset="100%" stop-color="#18181b"/></linearGradient></defs>
<rect width="800" height="600" fill="url(#bg)" stroke="#eab308" stroke-width="4"/>
<text x="400" y="80" text-anchor="middle" fill="#eab308" font-size="24" font-weight="bold" font-family="monospace">СУВЕРЕННЫЙ АРТЕФАКТ A18 // АНТИВАВИЛОН</text>
<text x="400" y="130" text-anchor="middle" fill="#ffffff" font-size="16" font-family="monospace">МАТРИЦА СУВЕРЕНИТЕТА (0+0=1)</text>
<line x1="100" y1="160" x2="700" y2="160" stroke="#3f3f46" stroke-width="1"/>
<text x="120" y="220" fill="#a1a1aa" font-size="14" font-family="monospace">ОРДЕР ID:</text>
<text x="260" y="220" fill="#ffffff" font-size="16" font-family="monospace">#{order_id}</text>
<text x="120" y="270" fill="#a1a1aa" font-size="14" font-family="monospace">ДЕРЖАТЕЛЬ:</text>
<text x="260" y="270" fill="#38bdf8" font-size="16" font-family="monospace">{client}</text>
<text x="120" y="320" fill="#a1a1aa" font-size="14" font-family="monospace">НОМИНАЛ:</text>
<text x="260" y="320" fill="#4ade80" font-size="16" font-family="monospace">{price} KZT [VERIFIED]</text>
<text x="120" y="370" fill="#a1a1aa" font-size="14" font-family="monospace">ПЕЧАТЬ (SEAL):</text>
<text x="260" y="370" fill="#eab308" font-size="14" font-family="monospace">{seal}</text>
<rect x="100" y="440" width="600" height="80" fill="#27272a" rx="8" stroke="#52525b"/>
<text x="400" y="485" text-anchor="middle" fill="#facc15" font-size="13" font-family="monospace">АКТИВИРОВАНО В РЕЕСТРЕ // ПОДТВЕРЖДЕНО КЛИРИНГОМ ЗА 1 СЕК</text>
{qr_block}
</svg>'''
    path = CERT_DIR / f"sovereign_cert_{order_id}.svg"
    path.write_text(svg, encoding="utf-8")
    return path

def main():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT id, client, price, seal, created_at FROM commercial_artifacts WHERE status='PAID' ORDER BY id")
    rows = cur.fetchall()
    conn.close()

    print(f"[*] Найдено PAID: {len(rows)}")
    ok, skipped = 0, 0
    for aid, client, price, seal, created in rows:
        path = CERT_DIR / f"sovereign_cert_{aid}.svg"
        if path.exists():
            skipped += 1
            continue
        try:
            render_svg(aid, client, seal or "N/A", price, created)
            ok += 1
            print(f"[+] A18-{aid} → {path.name}")
        except Exception as e:
            print(f"[!] A18-{aid} ошибка: {e}")
    print(f"\nГотово. Создано: {ok} | Уже было: {skipped}")

if __name__ == "__main__":
    main()
