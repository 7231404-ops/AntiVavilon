import hashlib
import tempfile
from pathlib import Path
from typing import Dict, Any, List
from core.db import get_conn

def run_reconciliation(acts_dir: Path = None) -> Dict[str, Any]:
    """
    Идемпотентный фоновый воркер самоисцеления.
    Находит рассинхронизированные заказы PAID без актов или файлов и восстанавливает их.
    """
    target_dir = Path(acts_dir) if acts_dir else Path(tempfile.gettempdir()) / "evidence_acts"
    target_dir.mkdir(parents=True, exist_ok=True)
    
    healed_orders: List[str] = []

    with get_conn() as conn:
        # Находим всех кандидатов: заказы PAID
        candidates = conn.execute("""
            SELECT 
                o.order_id,
                o.client_id,
                o.service_code,
                o.amount_kzt,
                o.evidence_ref,
                ca.act_number,
                ca.file_path,
                p.provenance_ref
            FROM orders o
            LEFT JOIN closing_acts ca ON ca.order_id = o.order_id
            JOIN provenance_records p ON p.order_id = o.order_id
            WHERE o.stage = 'PAID'
        """).fetchall()

        for row in candidates:
            order_id = row["order_id"]
            file_path = Path(row["file_path"]) if row["file_path"] else None
            needs_healing = False

            if not row["act_number"]:
                needs_healing = True
            elif not file_path or not file_path.exists():
                needs_healing = True

            if needs_healing:
                act_number = f"ACT_HEALED_{order_id}_{hashlib.sha256(order_id.encode()).hexdigest()[:8].upper()}"
                out_file = target_dir / f"{act_number}.txt"
                
                content = (
                    f"=== RECOVERED CLOSING ACT {act_number} ===\n"
                    f"Order ID: {order_id}\n"
                    f"Client ID: {row['client_id']}\n"
                    f"Amount: {row['amount_kzt']} KZT\n"
                    f"Evidence Ref: {row['evidence_ref']}\n"
                    f"Provenance Ref: {row['provenance_ref']}\n"
                    f"Reconciliation: AUTO_HEALED\n"
                )
                out_file.write_text(content, encoding="utf-8")
                act_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

                # Удаляем старые записи с битыми файлами для этого order_id
                conn.execute("DELETE FROM closing_acts WHERE order_id = ?", (order_id,))
                
                conn.execute("""
                    INSERT INTO closing_acts (act_number, order_id, amount_kzt, act_hash, file_path)
                    VALUES (?, ?, ?, ?, ?)
                """, (act_number, order_id, row["amount_kzt"], act_hash, str(out_file)))

                conn.execute("""
                    INSERT INTO audit_log (order_id, old_stage, new_stage, actor, reason)
                    VALUES (?, 'PAID', 'PAID', 'recovery_worker', 'RECONCILIATION: restored missing act/file')
                """, (order_id,))

                healed_orders.append(order_id)

    return {
        "healed_count": len(healed_orders),
        "healed_orders": healed_orders,
    }

if __name__ == "__main__":
    result = run_reconciliation()
    print(f"Reconciliation completed: {result['healed_count']} orders healed.")
