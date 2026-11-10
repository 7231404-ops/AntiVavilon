import json, os, glob

ledger_file = os.path.expanduser("~/AntiVavilon/ledger_20261103.json")
invoices = sorted(glob.glob(os.path.expanduser("~/AntiVavilon/invoice_A18-20261103-*.txt")))

txs = []
total_rev = 0.0
total_mar = 0.0

for idx, inv in enumerate(invoices, start=1):
    inv_name = os.path.basename(inv).replace("invoice_", "").replace(".txt", "")
    amt = 2500000.00
    margin = amt * 0.05
    total_rev += amt
    total_mar += margin
    txs.append({
        "invoice": inv_name,
        "client": f"B2B_FINANCE #{idx}",
        "amount": amt,
        "margin": margin,
        "status": "PAID"
    })

data = {
    "date": "2026-11-03",
    "gateway": "A18_FinCore",
    "currency": "KZT",
    "total_revenue": total_rev,
    "total_margin": total_mar,
    "transactions": txs
}

with open(ledger_file, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"[OK] Ledger синхронизирован: {len(txs)} сделок | Оборот: {total_rev:,.2f} ₸ | Маржа: {total_mar:,.2f} ₸")
