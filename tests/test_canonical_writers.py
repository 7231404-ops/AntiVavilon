#!/usr/bin/env python3
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modules.a18_market_validation.authority.deal_writer import write_deal
from modules.a18_market_validation.authority.contract_writer import write_contract
from modules.a18_market_validation.authority.invoice_writer import write_invoice
from modules.a18_market_validation.authority.payment_writer import write_payment

def test(writer, name, data):
    try:
        path = writer(data)
        assert Path(path).exists()
        written = json.loads(Path(path).read_text())
        assert list(data.values())[0] == list(written.values())[0]
        print(f'✓ {name} passed')
    except Exception as e:
        print(f'✗ {name} failed: {e}')
        sys.exit(1)

test(write_deal, 'deal_writer', {'deal_id': 'test_001', 'status': 'TEST'})
test(write_contract, 'contract_writer', {'contract_id': 'test_001', 'status': 'DRAFT'})
test(write_invoice, 'invoice_writer', {'invoice_id': 'test_001', 'status': 'CREATED'})
test(write_payment, 'payment_writer', {'payment_id': 'test_001', 'status': 'RECEIVED'})
print('All canonical writer tests passed.')
