"""Канонические пути для артефактов release_0002."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

PATHS = {
    "release": PROJECT_ROOT / "data/market_validation/releases/release_0002/release.json",
    "deal": PROJECT_ROOT / "data/market_validation/deals/release_0002/deal.json",
    "contract": PROJECT_ROOT / "data/market_validation/contracts/release_0002/contract.json",
    "invoice": PROJECT_ROOT / "data/market_validation/invoices/release_0002/invoice.json",
    "payment": PROJECT_ROOT / "data/market_validation/payments/release_0002/payment.json",
}
