import sys, json, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modules.a18_market_validation.authority.canonical_writer_guard import write_json, CANONICAL_PATHS

def test_rollback():
    deal_path = CANONICAL_PATHS["deal"]
    original = deal_path.read_text() if deal_path.exists() else "{}"
    try:
        data = {"deal_id": "rollback_test", "status": "TEST"}
        write_json("deal", data, writer_id="deal_writer")
        # портим файл после записи
        deal_path.write_text(deal_path.read_text() + "corrupted")
        # повторная запись должна вызвать откат и исключение
        try:
            write_json("deal", data, writer_id="deal_writer")
            print("✗ Rollback test failed: no exception raised")
            sys.exit(1)
        except IOError:
            print("✓ Rollback test passed: corrupted write detected")
    finally:
        deal_path.write_text(original)
        print("✓ Original deal restored")

if __name__ == "__main__":
    test_rollback()
