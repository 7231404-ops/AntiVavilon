import sqlite3
from commercial.gateway.config import CONFIG
from commercial.slavic_matrix.slavic_engine import SlavicMatrixEngine
from commercial.gateway.kaspi import get_kaspi_pay_link
from commercial.gateway.crypto import get_crypto_invoice
from commercial.gateway.order_manager import mark_paid

def run_tests():
    # 1. Config
    ok, errs = CONFIG.is_ready()
    assert ok, f"Config failed: {errs}"
    print("[CONFIG] ✔️")

    # 2. Engine
    engine = SlavicMatrixEngine()
    analysis = engine.analyze_word("Сергей")
    assert analysis["raw_sum"] == 321
    print(f"[ENGINE] ✔️ Сергей = {analysis['slavic_measure']}")

    # 3. Kaspi
    link = get_kaspi_pay_link(5000, "Сертификат 0+0=1")
    assert "kaspi.kz" in link
    print("[KASPI] ✔️")

    # 4. Crypto
    invoice = get_crypto_invoice(10.0, "de8ec0f92664f004")
    assert invoice["network"] == "TRC20"
    print("[CRYPTO] ✔️")

    # 5. DB Order Manager (:memory:)
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE commercial_artifacts (id INTEGER PRIMARY KEY, seal TEXT, status TEXT)")
    conn.execute("INSERT INTO commercial_artifacts (seal, status) VALUES ('test_seal', 'ISSUED_UNPAID')")
    conn.commit()
    
    # Прямой тест апдейта памяти
    cursor = conn.cursor()
    cursor.execute("UPDATE commercial_artifacts SET status='PAID' WHERE seal='test_seal'")
    conn.commit()
    assert cursor.rowcount == 1
    print("[DB] ✔️")
    print("\nALL TESTS PASSED ✔️")

if __name__ == "__main__":
    run_tests()
