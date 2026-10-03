import sys
import os
import json
import base64
import subprocess
import socket

def detect_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            out = subprocess.check_output("ip -4 addr show wlan0 2>/dev/null | grep -oP '(?<=inet\\s)\\d+(\\.\\d+){3}'", shell=True).decode().strip()
            if out:
                return out
        except Exception:
            pass
    return "127.0.0.1"

def make_qr_base64(url: str, order_id: str) -> str:
    tmp_dir = os.path.expanduser("~/AntiVavilon/tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    tmp_qr = os.path.join(tmp_dir, f"{order_id}_qr.png")
    
    try:
        cmd = ["qrencode", "-o", tmp_qr, "-s", "5", "-m", "1", url]
        subprocess.run(cmd, check=True)
        with open(tmp_qr, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return encoded
    finally:
        if os.path.exists(tmp_qr):
            os.remove(tmp_qr)

def render_svg(json_path: str, custom_url: str = None) -> dict:
    if not os.path.exists(json_path):
        print(f"[-] Файл не найден: {json_path}")
        return {}

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    order_id = data.get("order_id", "TCH20-UNKNOWN")
    name = data.get("client_name", "АРТЕФАКТ")
    bdate = data.get("birth_date", "НЕДОКУМЕНТИРОВАНО")
    root = data.get("matrix_root", 1)
    weight = data.get("total_weight", 0)
    v_root = data.get("harmonic_roots", {}).get("vowels_root", 0)
    c_root = data.get("harmonic_roots", {}).get("consonants_root", 0)
    seal = data.get("sha256_seal", "")
    issued = data.get("issued_at", "")
    node = data.get("node", "TCH-20 [КОСТАНАЙ]")

    verify_url = custom_url or f"http://{detect_lan_ip()}:8090/verify?order={order_id}"
    qr_b64 = make_qr_base64(verify_url, order_id)

    seal_parts = [seal[i:i+16] for i in range(0, 64, 16)]
    while len(seal_parts) < 4:
        seal_parts.append("")
    font_stack = "'Courier New', 'DejaVu Sans Mono', 'Roboto Mono', monospace"

    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 800 1130" width="100%" height="100%">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#07090e"/>
      <stop offset="100%" stop-color="#0d1424"/>
    </linearGradient>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffd700"/>
      <stop offset="100%" stop-color="#ffae00"/>
    </linearGradient>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(0, 240, 255, 0.04)" stroke-width="1"/>
    </pattern>
  </defs>

  <rect width="800" height="1130" fill="url(#bg)"/>
  <rect width="800" height="1130" fill="url(#grid)"/>

  <rect x="30" y="30" width="740" height="1070" fill="none" stroke="#00f0ff" stroke-width="1" stroke-opacity="0.3"/>
  <rect x="36" y="36" width="728" height="1058" fill="none" stroke="#00f0ff" stroke-width="2" stroke-opacity="0.7"/>

  <circle cx="40" cy="40" r="3" fill="#ffd700"/>
  <circle cx="760" cy="40" r="3" fill="#ffd700"/>
  <circle cx="40" cy="1090" r="3" fill="#ffd700"/>
  <circle cx="760" cy="1090" r="3" fill="#ffd700"/>

  <text x="400" y="90" font-family="{font_stack}" font-size="14" fill="#00f0ff" letter-spacing="4" text-anchor="middle">СУВЕРЕННЫЙ ЦИФРОВОЙ УЗЕЛ // {node}</text>
  <text x="400" y="130" font-family="{font_stack}" font-weight="bold" font-size="24" fill="url(#goldGrad)" letter-spacing="3" text-anchor="middle">ПАСПОРТ МАТРИЧНОГО АРТЕФАКТА</text>
  <text x="400" y="160" font-family="{font_stack}" font-size="11" fill="#7a8b9e" letter-spacing="2" text-anchor="middle">АКСИОМА СЧЁТА: 0 + 0 = 1 // ЧАСТОТНЫЙ БАЗИС: 432 Hz</text>

  <line x1="70" y1="185" x2="730" y2="185" stroke="#00f0ff" stroke-width="1" stroke-opacity="0.4"/>

  <text x="400" y="240" font-family="{font_stack}" font-size="12" fill="#6e849e" letter-spacing="2" text-anchor="middle">ДЕРЖАТЕЛЬ АРТЕФАКТА</text>
  <text x="400" y="285" font-family="{font_stack}" font-weight="bold" font-size="34" fill="#ffffff" letter-spacing="4" text-anchor="middle">{name}</text>
  <text x="400" y="315" font-family="{font_stack}" font-size="12" fill="#ffd700" letter-spacing="1" text-anchor="middle">ДАТА ФИКСАЦИИ: {bdate}</text>

  <rect x="250" y="355" width="300" height="190" rx="16" fill="rgba(0, 240, 255, 0.03)" stroke="#00f0ff" stroke-width="1.5" stroke-dasharray="8 4"/>
  <text x="400" y="390" font-family="{font_stack}" font-size="12" fill="#00f0ff" letter-spacing="2" text-anchor="middle">КОРЕНЬ МАТРИЦЫ БУКВИЦЫ</text>
  <text x="400" y="490" font-family="{font_stack}" font-weight="bold" font-size="96" fill="url(#goldGrad)" text-anchor="middle">{root}</text>
  <text x="400" y="525" font-family="{font_stack}" font-size="11" fill="#8da4be" text-anchor="middle">ПОЛНАЯ МЕРА ВЕСА: {weight}</text>

  <g transform="translate(100, 565)">
    <rect x="0" y="0" width="280" height="85" rx="10" fill="rgba(255, 255, 255, 0.02)" stroke="#1a2638" stroke-width="1"/>
    <text x="140" y="28" font-family="{font_stack}" font-size="11" fill="#7a8b9e" text-anchor="middle">ГАРМОНИКА ГЛАСНЫХ (V)</text>
    <text x="140" y="65" font-family="{font_stack}" font-weight="bold" font-size="26" fill="#00ff66" text-anchor="middle">{v_root}</text>

    <rect x="320" y="0" width="280" height="85" rx="10" fill="rgba(255, 255, 255, 0.02)" stroke="#1a2638" stroke-width="1"/>
    <text x="460" y="28" font-family="{font_stack}" font-size="11" fill="#7a8b9e" text-anchor="middle">ГАРМОНИКА СОГЛАСНЫХ (C)</text>
    <text x="460" y="65" font-family="{font_stack}" font-weight="bold" font-size="26" fill="#00f0ff" text-anchor="middle">{c_root}</text>
  </g>

  <g transform="translate(70, 675)">
    <rect x="0" y="0" width="660" height="150" rx="10" fill="rgba(0, 0, 0, 0.4)" stroke="#1a2638" stroke-width="1"/>
    <text x="25" y="35" font-family="{font_stack}" font-size="11" fill="#6e849e">ОРДЕР:</text>
    <text x="180" y="35" font-family="{font_stack}" font-size="12" fill="#ffffff" font-weight="bold">{order_id}</text>
    <text x="25" y="70" font-family="{font_stack}" font-size="11" fill="#6e849e">ВЫПУЩЕН:</text>
    <text x="180" y="70" font-family="{font_stack}" font-size="11" fill="#c2d1e0">{issued} (UTC+5)</text>
    <text x="25" y="105" font-family="{font_stack}" font-size="11" fill="#6e849e">ПРАВОВОЙ БАЗИС:</text>
    <text x="180" y="105" font-family="{font_stack}" font-size="12" fill="#ffd700">Информационная услуга (ст. 395 ГК РК)</text>
    <text x="25" y="135" font-family="{font_stack}" font-size="11" fill="#6e849e">РЕЕСТР:</text>
    <text x="180" y="135" font-family="{font_stack}" font-size="11" fill="#00ff66">SQLite // antivavilon.db [STATUS: ISSUED_CONFIRMED]</text>
  </g>

  <g transform="translate(70, 845)">
    <rect x="0" y="0" width="440" height="190" rx="10" fill="rgba(0, 240, 255, 0.02)" stroke="#00f0ff" stroke-width="1" stroke-opacity="0.3"/>
    <text x="220" y="28" font-family="{font_stack}" font-size="10" fill="#00f0ff" letter-spacing="1" text-anchor="middle">ПЛОМБА ЦЕЛОСТНОСТИ (SHA-256)</text>
    <text x="220" y="65" font-family="{font_stack}" font-weight="bold" font-size="13" fill="#ffffff" letter-spacing="2" text-anchor="middle">{seal_parts[0]}</text>
    <text x="220" y="95" font-family="{font_stack}" font-weight="bold" font-size="13" fill="#ffffff" letter-spacing="2" text-anchor="middle">{seal_parts[1]}</text>
    <text x="220" y="125" font-family="{font_stack}" font-weight="bold" font-size="13" fill="#ffffff" letter-spacing="2" text-anchor="middle">{seal_parts[2]}</text>
    <text x="220" y="155" font-family="{font_stack}" font-weight="bold" font-size="13" fill="#ffffff" letter-spacing="2" text-anchor="middle">{seal_parts[3]}</text>
    <text x="220" y="178" font-family="{font_stack}" font-size="9" fill="#6e849e" text-anchor="middle">HEX-DIGEST // ZERO MUTATION</text>

    <rect x="460" y="0" width="200" height="190" rx="10" fill="#ffffff" stroke="#00f0ff" stroke-width="1.5"/>
    <image x="485" y="12" width="150" height="150" xlink:href="data:image/png;base64,{qr_b64}"/>
    <text x="560" y="178" font-family="{font_stack}" font-size="9" fill="#07090e" font-weight="bold" text-anchor="middle">СКАНИРУЙ ДЛЯ ВЕРИФИКАЦИИ</text>
  </g>

  <text x="400" y="1065" font-family="{font_stack}" font-size="10" fill="#3e5066" text-anchor="middle">TCH-20 SOVEREIGN SYSTEM // KOSTANAY NODE // ZERO CLOUD DEPENDENCY</text>
</svg>'''

    out_svg = json_path.replace(".json", ".svg")
    with open(out_svg, "w", encoding="utf-8") as f:
        f.write(svg_content)

    out_pdf = json_path.replace(".json", ".pdf")
    out_png = json_path.replace(".json", ".png")

    # Конвертация через rsvg-convert (если установлен)
    try:
        subprocess.run(["rsvg-convert", "-f", "pdf", out_svg, "-o", out_pdf], check=True)
        subprocess.run(["rsvg-convert", "-f", "png", "-w", "1600", out_svg, "-o", out_png], check=True)
        pdf_status, png_status = True, True
    except Exception:
        pdf_status, png_status = False, False

    print(f"[+] SVG: {out_svg}")
    if pdf_status:
        print(f"[+] PDF: {out_pdf}")
        print(f"[+] PNG: {out_png}")
    print(f"[+] URL верификации: {verify_url}")

    return {"svg": out_svg, "pdf": out_pdf if pdf_status else None, "png": out_png if png_status else None}

if __name__ == "__main__":
    certs_dir = os.path.expanduser("~/AntiVavilon/data/certificates")
    from glob import glob
    files = glob(os.path.join(certs_dir, "*.json"))
    if files:
        latest = max(files, key=os.path.getctime)
        render_svg(latest)
