#!/usr/bin/env python3
import json
import hashlib
import sys
from pathlib import Path
from datetime import datetime, timezone

MANIFEST_PATH = Path("story_manifest.json")
ACT_PATH = Path("EVIDENCE_ACT.json")

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def compile_pack():
    print("[*] A18.OS Story Pack Compiler starting...")
    if not MANIFEST_PATH.exists():
        print(f"[-] Ошибка: {MANIFEST_PATH} не найден")
        sys.exit(1)

    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[-] JSON parse error: {e}")
        sys.exit(1)

    # Валидация протокола
    if manifest.get("schemaVersion") != "1.0.0-a18":
        print(f"[-] Неверный schemaVersion: {manifest.get('schemaVersion')}")
        sys.exit(1)

    protocol = manifest.get("meta", {}).get("protocol")
    if protocol != "A18.OS.TRANSCRIPT_ONLY":
        print(f"[-] Нарушение протокола: ожидается A18.OS.TRANSCRIPT_ONLY, получено {protocol}")
        sys.exit(1)

    slides = manifest.get("slides", [])
    if not slides:
        print("[-] Манифест не содержит слайдов")
        sys.exit(1)

    total_claims = 0
    verified_claims = 0
    unverified_claims = 0
    claims_registry = []

    for slide in slides:
        slide_id = slide.get("id")
        claims = slide.get("claims", [])
        if not claims:
            print(f"[-] Ошибка на слайде #{slide_id}: отсутствует хотя бы один клейм")
            sys.exit(1)

        for c in claims:
            total_claims += 1
            text = c.get("text", "")
            ev = c.get("evidence", {})
            claim_id = ev.get("claimId", "")
            status = ev.get("status", "")

            if not claim_id.startswith("CLM-"):
                print(f"[-] Некорректный claimId '{claim_id}' на слайде #{slide_id}")
                sys.exit(1)

            # Вычисление хеша текста клейма
            claim_hash = sha256_text(text.strip())
            ev["sha256"] = claim_hash

            if status == "VERIFIED":
                if not ev.get("sourceUri"):
                    print(f"[-] Критическое нарушение: Клейм {claim_id} отмечен VERIFIED без sourceUri")
                    sys.exit(1)
                verified_claims += 1
            else:
                unverified_claims += 1

            claims_registry.append({
                "slideId": slide_id,
                "claimId": claim_id,
                "status": status,
                "sha256": claim_hash,
                "text": text,
                "riskNote": ev.get("riskNote", "")
            })

    # Перезаписываем манифест с актуализированными хешами
    canonical_json = json.dumps(manifest, indent=2, ensure_ascii=False)
    manifest_hash = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()
    MANIFEST_PATH.write_text(canonical_json + "\n", encoding="utf-8")

    # Формирование официального акта
    act = {
        "protocol": "A18.OS.PROVENANCE_ACT_v1",
        "datasetId": manifest["meta"]["datasetId"],
        "compiledAt": datetime.now(timezone.utc).isoformat(),
        "manifestHash": manifest_hash,
        "summary": {
            "totalSlides": len(slides),
            "totalClaims": total_claims,
            "verified": verified_claims,
            "unverified": unverified_claims
        },
        "claimsRegistry": claims_registry
    }

    ACT_PATH.write_text(json.dumps(act, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    
    print(f"[+] Компиляция завершена успешно.")
    print(f"    - Слайдов: {len(slides)}")
    print(f"    - Утверждений (Claims): {total_claims} (Unverified: {unverified_claims}, Verified: {verified_claims})")
    print(f"    - Манифест SHA-256: {manifest_hash}")
    print(f"    - Акт верификации сохранен в: {ACT_PATH}")

if __name__ == "__main__":
    compile_pack()
