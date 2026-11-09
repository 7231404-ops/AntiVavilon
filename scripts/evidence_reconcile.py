#!/usr/bin/env python3
"""Evidence Gate 3 — reconciliation.

Находит PAID commercial_artifacts в antivavilon.db, которых нет в evidence_log,
и (с --apply) досоздаёт записи PAY-ART-{seal}.

Timestamp берётся из commercial_artifacts.created_at (не time.time()).
Маркеры GATE3_BACKFILL_START / GATE3_ACTIVE обрамляют batch.
"""
import argparse, sqlite3, sys, time
from datetime import datetime
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
COMM_DB = BASE / "antivavilon.db"
EVID_DB = BASE / "data" / "knowledge_base.db"


def parse_ts(s):
    if not s:
        return None
    s = str(s).split("+")[0].split("Z")[0].strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%d %H:%M:%S.%f"):
        try:
            return int(datetime.strptime(s, fmt).timestamp())
        except ValueError:
            pass
    try:
        return int(s)
    except (ValueError, TypeError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="Досоздать записи (без флага — dry-run)")
    args = ap.parse_args()

    ec = sqlite3.connect(f"file:{EVID_DB}?mode=ro", uri=True)
    existing = {r[0] for r in ec.execute(
        "SELECT act_id FROM evidence_log WHERE act_id LIKE 'PAY-ART-%'"
    ).fetchall()}
    ec.close()
    print(f"[reconcile] existing PAY-ART-* in evidence_log: {len(existing)}")

    cc = sqlite3.connect(f"file:{COMM_DB}?mode=ro", uri=True)
    cc.row_factory = sqlite3.Row
    paid = cc.execute(
        "SELECT id, client, price, seal, created_at FROM commercial_artifacts WHERE status='PAID' ORDER BY id"
    ).fetchall()
    cc.close()
    print(f"[reconcile] PAID commercial_artifacts: {len(paid)}")

    missing = []
    for r in paid:
        if not r["seal"]:
            print(f"[skip] artifact id={r['id']} — seal NULL")
            continue
        act_id = f"PAY-ART-{r['seal']}"
        if act_id not in existing:
            missing.append(r)

    print(f"[reconcile] missing in evidence_log: {len(missing)}")
    for r in missing:
        ts = parse_ts(r["created_at"])
        ts_str = datetime.fromtimestamp(ts).strftime("%Y-%m-%d") if ts else "?"
        print(f"  id={r['id']:>3} seal={r['seal'][:16]:<16} client={(r['client'] or '')[:20]:<20} price={r['price']:<7} created={ts_str}")

    if not args.apply:
        print("\n[DRY-RUN] --apply не указан, ничего не записано.")
        return 0

    if not missing:
        print("\n[APPLY] нечего досоздавать.")
        return 0

    sys.path.insert(0, str(BASE))
    from verify_then_regenerate import log_fact_to_evidence

    ok = log_fact_to_evidence(
        act_id="GATE3_BACKFILL_START",
        node_id="TCH-20-RECONCILE",
        source="backfill_marker",
        payload_dict={
            "event": "GATE3_BACKFILL_START",
            "n_expected": len(missing),
            "note": "commercial_artifacts PAID pre-Gate3, backfill begin",
            "started_at": int(time.time()),
        },
    )
    print(f"[MARKER] GATE3_BACKFILL_START ok={ok}")

    ok_c = dup = err = 0
    for r in missing:
        ts = parse_ts(r["created_at"]) or int(time.time())
        payload = {
            "event": "PAYMENT_CONFIRMED",
            "artifact_id": r["id"],
            "client": r["client"],
            "amount": r["price"],
            "currency": "KZT",
            "seal": r["seal"],
            "source": "legacy_backfill_gate3",
            "timestamp": ts,
            "backfill": True,
            "original_created_at": r["created_at"],
        }
        try:
            res = log_fact_to_evidence(
                act_id=f"PAY-ART-{r['seal']}",
                node_id="TCH-20-RECONCILE",
                source="legacy_backfill",
                payload_dict=payload,
            )
            if res: ok_c += 1
            else:   dup += 1
        except Exception as e:
            err += 1
            print(f"[ERR] {r['seal']}: {e}")

    ok = log_fact_to_evidence(
        act_id="GATE3_ACTIVE",
        node_id="TCH-20-RECONCILE",
        source="backfill_marker",
        payload_dict={
            "event": "GATE3_ACTIVE",
            "n_backfilled": ok_c,
            "n_dup": dup,
            "n_err": err,
            "note": "all new PAY-ART-* written by kaspi_gate VTR hook",
            "activated_at": int(time.time()),
        },
    )
    print(f"[MARKER] GATE3_ACTIVE ok={ok}")

    print(f"\n[APPLY] ok={ok_c} dup={dup} err={err}")
    return 0 if err == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
