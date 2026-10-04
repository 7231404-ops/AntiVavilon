#!/usr/bin/env python3
"""Встраивает QR в боевой seal_and_certify + расширяет verify_server"""
from pathlib import Path

BASE = Path.home() / "AntiVavilon"

# ============ 1. Патч kaspi_gate.py ============
kg = BASE / "scripts" / "kaspi_gate.py"
code = kg.read_text(encoding="utf-8")

# 1.1. Добавляем импорт наверху (после существующих импортов)
if "from render_certificate import make_qr_base64" not in code:
    import_marker = "from pathlib import Path"
    qr_import = (
        "from pathlib import Path\n"
        "import sys\n"
        "sys.path.insert(0, str(Path.home() / \"AntiVavilon\" / \"scripts\"))\n"
        "from render_certificate import make_qr_base64, detect_lan_ip\n"
    )
    code = code.replace(import_marker, qr_import, 1)

# 1.2. Готовим QR-переменные перед svg_content
old_marker = '    cert_path = CERT_DIR / f"sovereign_cert_{order_id}.svg"\n    svg_content = f"""<svg'
new_marker = (
    '    cert_path = CERT_DIR / f"sovereign_cert_{order_id}.svg"\n'
    '    # --- QR-верификация ---\n'
    '    try:\n'
    '        verify_url = f"http://{detect_lan_ip()}:8090/verify?order=A18-{order_id}"\n'
    '        qr_b64 = make_qr_base64(verify_url, f"A18-{order_id}")\n'
    '    except Exception as e:\n'
    '        print(f"[!] QR не сгенерирован: {e}", flush=True)\n'
    '        qr_b64 = ""\n'
    '    qr_block = ""\n'
    '    if qr_b64:\n'
    '        qr_block = (\n'
    '            f\'<g transform="translate(595, 195)">\'\n'
    '            f\'<rect x="0" y="0" width="140" height="140" fill="#ffffff" stroke="#eab308" stroke-width="1"/>\'\n'
    '            f\'<image x="8" y="8" width="124" height="124" xlink:href="data:image/png;base64,{qr_b64}"/>\'\n'
    '            f\'<text x="70" y="160" text-anchor="middle" fill="#eab308" font-size="10" font-family="monospace">QR-ВЕРИФИКАЦИЯ</text>\'\n'
    '            f\'</g>\'\n'
    '        )\n'
    '    svg_content = f"""<svg'
)
code = code.replace(old_marker, new_marker, 1)

# 1.3. Вставляем qr_block в SVG перед </svg>
old_svg_end = '<text x="400" y="485" text-anchor="middle" fill="#facc15" font-size="13" font-family="monospace">АКТИВИРОВАНО В РЕЕСТРЕ // ПОДТВЕРЖДЕНО КЛИРИНГОМ ЗА 1 СЕК</text>\n</svg>"""'
new_svg_end = '<text x="400" y="485" text-anchor="middle" fill="#facc15" font-size="13" font-family="monospace">АКТИВИРОВАНО В РЕЕСТРЕ // ПОДТВЕРЖДЕНО КЛИРИНГОМ ЗА 1 СЕК</text>\n{qr_block}\n</svg>"""'
code = code.replace(old_svg_end, new_svg_end, 1)

# 1.4. Добавляем xmlns:xlink в корневой <svg> (обязательно для <image>)
code = code.replace(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600"',
    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 800 600"',
    1
)

kg.write_text(code, encoding="utf-8")
print("[+] kaspi_gate.py: QR-блок встроен")

# ============ 2. Патч verify_server.py ============
vs = BASE / "scripts" / "verify_server.py"
vcode = vs.read_text(encoding="utf-8")

old_lookup = '''            conn = sqlite3.connect(DB_PATH)                              cur = conn.cursor()
            cur.execute("SELECT client_name, matrix_root, total_weight, sha_seal, issued_at, status FROM certificates WHERE order_id = ?", (order_id,))
            row = cur.fetchone()
            conn.close()'''
new_lookup = '''            conn = sqlite3.connect(DB_PATH)                              cur = conn.cursor()
            row = None
            source = "CERTIFICATES"
            cur.execute("SELECT client_name, matrix_root, total_weight, sha_seal, issued_at, status FROM certificates WHERE order_id = ?", (order_id,))
            row = cur.fetchone()
            if not row and order_id.startswith("A18-"):
                art_id = order_id.replace("A18-", "")
                cur.execute("SELECT client, price, seal, seal, created_at, status FROM commercial_artifacts WHERE id = ?", (art_id,))
                row = cur.fetchone()
                source = "COMMERCIAL_ARTIFACTS"
            conn.close()'''
vcode = vcode.replace(old_lookup, new_lookup, 1)

vs.write_text(vcode, encoding="utf-8")
print("[+] verify_server.py: расширен поиск в commercial_artifacts")
