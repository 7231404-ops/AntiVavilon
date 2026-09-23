#!/usr/bin/env python3

import json
import re
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "antivavilon.db"
LOG_PATH = BASE_DIR / "logs" / "sync_errors.log"

READ_ONLY_SQL = "file:{}?mode=ro"

def load_paid_events():
    events = {}

    if not LOG_PATH.exists():
        return events

    try:
        text = LOG_PATH.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return events

    pattern = re.compile(
        r"ORDER_MARKED_PAID\s*\|\s*"
        r"id=(\d+)\s*\|\s*"
        r"client=(.*?)\s*\|\s*"
        r"seal=([0-9a-fA-F]+)\s*\|\s*"
        r"price=([0-9.]+)"
    )

    for match in pattern.finditer(text):
        order_id = int(match.group(1))
        events[order_id] = {
            "client": match.group(2).strip(),
            "seal": match.group(3),
            "price": match.group(4),
        }

    return events


def parse_data(raw):
    if not raw:
        return {}

    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def detect_currency(data):
    currency = data.get("currency")

    if currency:
        return str(currency)

    if data.get("price_usdt") is not None:
        return "USDT_UNSPECIFIED"

    return "UNRESOLVED"


def detect_tx(data):
    return (
        data.get("txid")
        or data.get("tx_hash")
        or data.get("transaction_id")
        or data.get("transaction_hash")
        or ""
    )


def detect_product(data):
    return (
        data.get("product")
        or data.get("title")
        or data.get("artifact")
        or ""
    )


def classify(row, data, paid_event):
    db_status = str(row["status"] or "").upper()
    inner_status = str(data.get("status") or "").upper()

    tx = detect_tx(data)
    currency = detect_currency(data)

    if db_status != "PAID":
        return "NOT_PAID"

    # Strongest currently available local transition evidence.
    if paid_event and tx and currency != "UNRESOLVED":
        return "EVIDENCE_PRESENT"

    if paid_event:
        return "EVIDENCE_PARTIAL"

    if tx and currency != "UNRESOLVED":
        return "EVIDENCE_PRESENT"

    if tx:
        return "EVIDENCE_PARTIAL"

    return "RECORDED"


def provenance(row, data, paid_event):
    if paid_event:
        return "commercial/gateway/order_manager -> mark_paid"

    product = str(data.get("product") or "").upper()
    title = str(data.get("title") or "")

    if "AI_FACTORY" in product or "AI-ФАБРИКА" in title.upper():
        return "remote_bot -> order_ai_factory_artifact (creation path)"

    if row["price"] == 5000 and data.get("analysis") is not None:
        return "commercial/slavic_matrix/artifact_issuer (creation path)"

    if data.get("txid") or data.get("tx_hash"):
        return "TRON/crypto-style artifact record (exact writer unresolved)"

    return "UNKNOWN"


def main():
    print("=" * 110)
    print("A18 PAYMENT PROVENANCE AUDIT — READ ONLY")
    print("=" * 110)
    print(f"DB:  {DB_PATH}")
    print(f"LOG: {LOG_PATH}")
    print("MODE: SELECT/READ ONLY — NO DATABASE MODIFICATIONS")
    print()

    if not DB_PATH.exists():
        print("ERROR: antivavilon.db not found")
        return 2

    paid_events = load_paid_events()

    # URI read-only connection.
    db_uri = READ_ONLY_SQL.format(DB_PATH)
    conn = sqlite3.connect(db_uri, uri=True)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("""
            SELECT
                id,
                client,
                price,
                seal,
                data,
                status,
                created_at
            FROM commercial_artifacts
            ORDER BY id
        """).fetchall()
    finally:
        conn.close()

    headers = [
        "ID", "PRICE", "STATUS", "CURRENCY", "TX",
        "PAID_EVENT", "PROVENANCE", "CLASS"
    ]

    print(
        f"{headers[0]:>3} "
        f"{headers[1]:>8} "
        f"{headers[2]:>10} "
        f"{headers[3]:<18} "
        f"{headers[4]:<32} "
        f"{headers[5]:<10} "
        f"{headers[6]:<48} "
        f"{headers[7]}"
    )
    print("-" * 150)

    summary = {
        "PAID": 0,
        "RECORDED": 0,
        "EVIDENCE_PARTIAL": 0,
        "EVIDENCE_PRESENT": 0,
        "NOT_PAID": 0,
    }

    total_paid_price = 0

    for row in rows:
        data = parse_data(row["data"])

        currency = detect_currency(data)
        tx = detect_tx(data)
        product = detect_product(data)

        paid_event = paid_events.get(row["id"])
        classification = classify(row, data, paid_event)
        source = provenance(row, data, paid_event)

        status = str(row["status"] or "").upper()

        if status == "PAID":
            summary["PAID"] += 1
            total_paid_price += float(row["price"] or 0)

        summary[classification] = summary.get(classification, 0) + 1

        tx_display = tx[:30] if tx else "-"
        event_display = "YES" if paid_event else "NO"

        print(
            f"{row['id']:>3} "
            f"{str(row['price']):>8} "
            f"{status:>10} "
            f"{currency:<18} "
            f"{tx_display:<32} "
            f"{event_display:<10} "
            f"{source:<48} "
            f"{classification}"
        )

        # Detailed warning for contradictory internal status.
        inner_status = str(data.get("status") or "").upper()

        if status == "PAID" and inner_status and inner_status != "PAID":
            print(
                f"    WARNING: DB status=PAID but data.status={inner_status}"
            )

        if status == "PAID" and not currency or (
            status == "PAID" and currency == "UNRESOLVED"
        ):
            print("    WARNING: currency unresolved")

        if status == "PAID" and not tx:
            print("    WARNING: transaction identifier absent")

        if product:
            print(f"    product/title: {product}")

        if row["seal"]:
            print(f"    seal: {row['seal']}")

        if row["created_at"]:
            print(f"    created_at: {row['created_at']}")

    print()
    print("=" * 110)
    print("SUMMARY")
    print("=" * 110)

    print(f"commercial_artifacts rows : {len(rows)}")
    print(f"PAID rows                  : {summary['PAID']}")
    print(f"SUM(price) for PAID        : {total_paid_price:g}")
    print(f"ORDER_MARKED_PAID events   : {len(paid_events)}")
    print()
    print(f"RECORDED                   : {summary['RECORDED']}")
    print(f"EVIDENCE_PARTIAL           : {summary['EVIDENCE_PARTIAL']}")
    print(f"EVIDENCE_PRESENT           : {summary['EVIDENCE_PRESENT']}")

    print()
    print("INTERPRETATION:")
    print("  PAID = historical database state.")
    print("  PAID != verified payment.")
    print("  Currency/transaction data are reported only when present.")
    print("  No historical record was modified.")

    print()
    print("Evidence Gate rule:")
    print("  No Evidence -> no Verification -> risk remains open.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
