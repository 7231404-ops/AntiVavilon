#!/usr/bin/env python3
import sqlite3
from pathlib import Path
from commercial.gateway.logger import logger
from commercial.gateway.certificate_renderer import CertificateRenderer

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "antivavilon.db"

def process_orders():
    if not DB_PATH.exists():
        return

    renderer = CertificateRenderer()

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # Обрабатываем все оплаченные заказы, у которых еще нет готового сертификата
        cursor.execute("SELECT id, client, price, seal, status FROM commercial_artifacts WHERE status='PAID'")
        paid_orders = cursor.fetchall()
        
        for row in paid_orders:
            order_id, client, price, seal, status = row
            cert_path = ROOT_DIR / "assets" / "certificates" / f"certificate_{seal[:16]}.svg"
            
            if not cert_path.exists():
                rendered = renderer.render(seal)
                logger.info(f"CERTIFICATE_RENDERED | id={order_id} | client={client} | path={rendered}")
                print(f"[CERT_ISSUED] ✔️ Для {client}: {rendered.name}")

if __name__ == "__main__":
    process_orders()
