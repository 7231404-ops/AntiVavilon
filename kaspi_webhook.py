#!/usr/bin/env python3
"""A18 Kaspi Webhook → settle_lead (единая точка: БД + pipeline + АВР + Evidence + TG)"""

import os
import sys
import json
import hmac
import hashlib
from http.server import HTTPServer, BaseHTTPRequestHandler

BASE = "/data/data/com.termux/files/home/AntiVavilon"
sys.path.insert(0, BASE)

from auto_settle import settle_lead

PORT = 8765
HOST = "0.0.0.0"
WEBHOOK_SECRET = os.environ.get("KASPI_WEBHOOK_SECRET", "")


def verify_signature(raw_body: bytes, signature: str) -> bool:
    if not WEBHOOK_SECRET:
        return True  # без секрета — пропускаем (dev)
    if not signature:
        return False
    expected = "sha256=" + hmac.new(
        WEBHOOK_SECRET.encode("utf-8"), raw_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature.strip())


def process_payload(payload: dict) -> bool:
    event = payload.get("event", "")
    status = None
    amount = 0.0
    order_id = None
    client = "Клиент Kaspi"

    if event == "invoice.status_changed" or "invoice" in payload:
        inv = payload.get("invoice", {})
        status = inv.get("status")
        amount = float(inv.get("amount", 0) or 0)
        order_id = inv.get("external_order_id") or inv.get("kaspi_invoice_id") or str(inv.get("id", ""))
        client = inv.get("client_name") or inv.get("client_phone") or client
    else:
        status = (
            payload.get("status")
            or payload.get("payment", {}).get("status")
            or payload.get("data", {}).get("status")
        )
        amount = float(
            payload.get("amount")
            or payload.get("payment", {}).get("sum", {}).get("amount")
            or payload.get("data", {}).get("amount")
            or 0
        )
        order_id = (
            payload.get("orderNumber")
            or payload.get("order_id")
            or payload.get("externalId")
            or payload.get("paymentId")
            or payload.get("data", {}).get("externalId")
        )
        if payload.get("client_name"):
            client = payload["client_name"]

    status_norm = str(status or "").lower()
    paid = status_norm in {"paid", "processed", "success", "completed", "approved", "оплачен"}

    if paid and amount > 0:
        name = client if client != "Клиент Kaspi" else (order_id or "Клиент Kaspi")
        print(f"💰 [WEBHOOK] {amount:,.2f} ₸ | {name} | order={order_id}")
        settle_lead(name, amount)
        return True

    print(f"[WEBHOOK] ignore event={event} status={status} amount={amount}")
    return False


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[HTTP] {args[0] if args else ''}")

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"status":"ok","service":"A18-Kaspi-Webhook"}')

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        sig = self.headers.get("X-Webhook-Signature", "") or self.headers.get("X-Signature", "")

        if not verify_signature(body, sig):
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b'{"error":"invalid signature"}')
            return

        try:
            payload = json.loads(body.decode("utf-8") or "{}")
            ok = process_payload(payload)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"received": True, "processed": ok}).encode())
        except Exception as e:
            print(f"[WEBHOOK ERROR] {e}")
            self.send_response(400)
            self.end_headers()


def main():
    print(f"🚀 A18 Webhook → settle_lead на порту {PORT}")
    HTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
