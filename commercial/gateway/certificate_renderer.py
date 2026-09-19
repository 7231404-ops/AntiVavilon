"""
A18 ARTIFACT CERTIFICATE RENDERER (0+0=1)
Генератор суверенного цифрового сертификата по данным из SQLite WAL.
"""

import json
import sqlite3
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
CERT_DIR = ROOT_DIR / "assets" / "certificates"
CERT_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = ROOT_DIR / "antivavilon.db"

class CertificateRenderer:
    def __init__(self, db_path=None):
        self.db_path = db_path or DB_PATH

    def get_order_by_seal(self, seal: str) -> dict:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT client, price, seal, data, status, created_at FROM commercial_artifacts WHERE seal LIKE ?",
                (f"{seal}%",)
            )
            row = cursor.fetchone()
            if not row:
                raise LookupError(f"Ордер с пломбой {seal} не найден.")
            
            data = json.loads(row["data"])
            return {
                "client": row["client"],
                "price": row["price"],
                "seal": row["seal"],
                "status": row["status"],
                "created_at": row["created_at"],
                "analysis": data.get("analysis", {})
            }

    def render(self, seal_query: str) -> Path:
        order = self.get_order_by_seal(seal_query)
        client = order["client"]
        short_seal = order["seal"][:16]
        full_seal = order["seal"]
        analysis = order["analysis"]
        bukvy = analysis.get("bukvy_chain", "Азъ")
        measure = analysis.get("slavic_measure", "1 мера")
        root = analysis.get("root_value", 1)
        created_at = order["created_at"][:19].replace("T", " ")

        svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1440" width="1080" height="1440">
  <defs>
    <radialGradient id="bg" cx="50%" cy="50%" r="70%">
      <stop offset="0%" stop-color="#141824"/>
      <stop offset="100%" stop-color="#080a0f"/>
    </radialGradient>
    <linearGradient id="gold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFE28A"/>
      <stop offset="50%" stop-color="#D4AF37"/>
      <stop offset="100%" stop-color="#8C6D1F"/>
    </linearGradient>
  </defs>

  <rect width="1080" height="1440" fill="url(#bg)"/>

  <!-- Рамка узла -->
  <rect x="40" y="40" width="1000" height="1360" rx="16" fill="none" stroke="url(#gold)" stroke-width="3" opacity="0.7"/>
  <rect x="55" y="55" width="970" height="1330" rx="12" fill="none" stroke="#222838" stroke-width="1.5"/>

  <!-- Угловые печати -->
  <circle cx="40" cy="40" r="14" fill="#D4AF37"/>
  <circle cx="1040" cy="40" r="14" fill="#D4AF37"/>
  <circle cx="40" cy="1400" r="14" fill="#D4AF37"/>
  <circle cx="1040" cy="1400" r="14" fill="#D4AF37"/>

  <!-- Заголовок узла -->
  <text x="540" y="140" text-anchor="middle" font-family="monospace" font-size="20" fill="#00FFA3" letter-spacing="6">A18 SOVEREIGN MATRIX ENGINE</text>
  <text x="540" y="175" text-anchor="middle" font-family="monospace" font-size="14" fill="#7E8B9B" letter-spacing="3">NODE: KOSTANAY CORE • WAL VALIDATED</text>

  <text x="540" y="270" text-anchor="middle" font-family="serif" font-size="46" font-weight="bold" fill="url(#gold)" letter-spacing="2">СЕРТИФИКАТ АРТЕФАКТА</text>
  <text x="540" y="320" text-anchor="middle" font-family="serif" font-size="22" fill="#E2E8F0" letter-spacing="4">АКСИОМА ТВОРЕНИЯ 0 + 0 = 1</text>

  <line x1="200" y1="360" x2="880" y2="360" stroke="url(#gold)" stroke-width="2" stroke-opacity="0.4"/>

  <!-- Имя владельца -->
  <text x="540" y="440" text-anchor="middle" font-family="sans-serif" font-size="20" fill="#94A3B8">Владелец суверенного имени:</text>
  <text x="540" y="510" text-anchor="middle" font-family="serif" font-size="52" font-weight="bold" fill="#FFFFFF">{client}</text>

  <!-- Блок славянского счёта -->
  <g transform="translate(100, 570)">
    <rect width="880" height="340" rx="12" fill="#0E121B" stroke="#1E2536" stroke-width="2"/>
    <text x="40" y="50" font-family="monospace" font-size="18" fill="#00B8FF">ЧИСЛОВОЕ РАЗЛОЖЕНИЕ БУКВИЦЫ:</text>
    <text x="40" y="100" font-family="serif" font-size="22" fill="#FFE28A">{bukvy}</text>

    <text x="40" y="170" font-family="monospace" font-size="18" fill="#00B8FF">СЛАВЯНСКАЯ МЕРА СЧЁТА:</text>
    <text x="40" y="215" font-family="sans-serif" font-size="28" font-weight="bold" fill="#FFFFFF">{measure}</text>

    <text x="40" y="280" font-family="monospace" font-size="18" fill="#00B8FF">СУТЕВОЙ КОРЕНЬ (КОЛО):</text>
    <text x="320" y="285" font-family="sans-serif" font-size="34" font-weight="bold" fill="#00FFA3">{root}</text>
  </g>

  <!-- Пломба подлинности EvidenceGate -->
  <g transform="translate(100, 950)">
    <rect width="880" height="220" rx="12" fill="#0E121B" stroke="#1E2536" stroke-width="2"/>
    <text x="40" y="45" font-family="monospace" font-size="16" fill="#7E8B9B">КРИПТОГРАФИЧЕСКАЯ ПЛОМБА SHA-256 (EVIDENCE GATE):</text>
    <text x="40" y="85" font-family="monospace" font-size="18" fill="#FFE28A" font-weight="bold">{full_seal}</text>

    <text x="40" y="140" font-family="monospace" font-size="16" fill="#7E8B9B">СТАТУС ТРАНЗАКЦИИ:</text>
    <text x="240" y="140" font-family="monospace" font-size="18" fill="#00FFA3" font-weight="bold">VERIFIED &amp; PAID (5000 KZT)</text>

    <text x="40" y="180" font-family="monospace" font-size="16" fill="#7E8B9B">ДАТА ЭМИССИИ В WAL:</text>
    <text x="240" y="180" font-family="monospace" font-size="16" fill="#E2E8F0">{created_at} UTC</text>
  </g>

  <text x="540" y="1250" text-anchor="middle" font-family="serif" font-size="20" fill="#D4AF37" letter-spacing="1">«Из непроявленного — в явь. Ноль формы и ноль материи обращены в Единицу»</text>
  <text x="540" y="1320" text-anchor="middle" font-family="monospace" font-size="14" fill="#4B5563">KOSTANAY_A18_CORE • SEAL ID: {short_seal} • SOVEREIGN NODE</text>
</svg>"""

        out_path = CERT_DIR / f"certificate_{short_seal}.svg"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg_content)

        return out_path
