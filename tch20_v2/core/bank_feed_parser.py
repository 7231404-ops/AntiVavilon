import hashlib
import hmac
import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger("bank_feed_parser")

def parse_1c_statement(file_path: Path | str) -> list[dict[str, str]]:
    path = Path(file_path)
    content = path.read_text(encoding="utf-8", errors="replace")
    
    docs = []
    current_doc = None
    
    for line in content.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("СекцияДокумент="):
            current_doc = {"_type": line.split("=", 1)[1]}
            continue
        if line == "КонецДокумента":
            if current_doc:
                docs.append(current_doc)
                current_doc = None
            continue
        if current_doc is not None and "=" in line:
            k, v = line.split("=", 1)
            current_doc[k.strip()] = v.strip()
            
    return docs

def extract_incoming_payments(docs: list[dict[str, str]]) -> list[dict[str, Any]]:
    payments = []
    for doc in docs:
        purpose = doc.get("НазначениеПлатежа", "")
        if "ORD-" not in purpose:
            continue
        
        words = purpose.replace(";", " ").replace(",", " ").split()
        order_id = None
        for w in words:
            if w.startswith("ORD-"):
                order_id = w.strip()
                break
                
        if not order_id:
            continue
            
        amount_kzt = float(doc.get("Сумма", "0.0").replace(",", "."))
        tx_id = doc.get("Номер", "0")
        date_str = doc.get("Дата", "")
        
        payments.append({
            "order_id": order_id,
            "amount_kzt": amount_kzt,
            "transaction_id": str(tx_id),
            "external_reference": f"1C_DOC_{tx_id}_{date_str}",
            "date": date_str,
            "payer_bin": doc.get("ПлательщикБИН-ИИН", ""),
            "payer_name": doc.get("Плательщик", ""),
            "purpose": purpose
        })
    return payments

def build_trusted_artifacts(payment: dict[str, Any], verification_key: str, output_dir: Path | str) -> tuple[Path, Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    order_id = payment["order_id"]
    
    auth_payload = {
        "order_id": order_id,
        "amount_kzt": float(payment["amount_kzt"]),
        "transaction_id": str(payment["transaction_id"]),
        "source": "bank_statement_1c",
        "external_reference": payment["external_reference"],
        "source_timestamp": payment["date"],
        "authentication_method": "BANK_STATEMENT_DIGITAL_DIGEST"
    }
    
    can_bytes = json.dumps(auth_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload_hash = hashlib.sha256(can_bytes).hexdigest().upper()
    signature = hmac.new(verification_key.encode("utf-8"), can_bytes, hashlib.sha256).hexdigest().upper()
    
    # 1. Evidence Artifact
    ev_doc = {
        "order_id": order_id,
        "amount_kzt": float(payment["amount_kzt"]),
        "transaction_id": str(payment["transaction_id"]),
        "source": "bank_statement_1c",
        "external_reference": payment["external_reference"],
        "source_timestamp": payment["date"],
        "authentication_method": "BANK_STATEMENT_DIGITAL_DIGEST",
        "trusted_payload_hash": payload_hash,
        "authenticated_payload": auth_payload,
        "source_signature": signature,
        "signature_algorithm": "hmac-sha256"
    }
    can_ev = json.dumps(ev_doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ev_doc["proof_hash"] = hashlib.sha256(can_ev).hexdigest().upper()
    
    ev_file = output_dir / f"{order_id}_trusted_evidence.json"
    ev_file.write_text(json.dumps(ev_doc, indent=2, ensure_ascii=False), encoding="utf-8")
    
    # 2. Provenance Artifact
    prov_doc = {
        "order_id": order_id,
        "amount_kzt": float(payment["amount_kzt"]),
        "transaction_id": str(payment["transaction_id"]),
        "source": "bank_statement_1c",
        "external_reference": payment["external_reference"],
        "source_timestamp": payment["date"],
        "authentication_method": "BANK_STATEMENT_DIGITAL_DIGEST",
        "trusted_payload_hash": payload_hash,
        "source_signature": signature,
        "signature_algorithm": "hmac-sha256"
    }
    can_prov = json.dumps(prov_doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    prov_doc["provenance_hash"] = hashlib.sha256(can_prov).hexdigest().upper()
    
    prov_file = output_dir / f"{order_id}_trusted_provenance.json"
    prov_file.write_text(json.dumps(prov_doc, indent=2, ensure_ascii=False), encoding="utf-8")
    
    return ev_file, prov_file
