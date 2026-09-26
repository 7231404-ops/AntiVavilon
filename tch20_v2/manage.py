#!/usr/bin/env python3
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from core.db import init_schema, get_conn
from core.evidence_gate import StateMachine
from core.act_generator import generate_signed_act, ActGenerationBlocked
from core.gold_gate import verify_gold, GoldGateBlocked


def usage():
    print("""
TCH-20 v2 CLI

  init
  new <order> <client> <sum>
  claim <order> "<message>"
  verify <order> <evidence_file> <verifier>
  provenance <order> <provenance_file> <verifier>
  paid <order> <verifier>gold <order> <verifier>\n
  act <order>
  log <order>
""")


def main():
    if len(sys.argv) < 2:
        usage()
        return

    cmd = sys.argv[1]

    try:
        if cmd == "init":
            init_schema()
            print("OK: database initialized")

        elif cmd == "new":
            StateMachine.create_order(
                sys.argv[2],
                sys.argv[3],
                "TCH20-PILOT",
                float(sys.argv[4])
            )
            print("OK: INVOICE_ISSUED")

        elif cmd == "claim":
            StateMachine.claim_payment(
                sys.argv[2],
                sys.argv[3]
            )
            print("OK: PAYMENT_PENDING_VERIFICATION")
            print("PAID NOT SET")

        elif cmd == "verify":
            result = StateMachine.verify_and_close(
                sys.argv[2],
                sys.argv[3],
                sys.argv[4]
            )
            print(f"OK: {result['stage']}")

        elif cmd == "provenance":
            result = StateMachine.verify_provenance(
                sys.argv[2],
                sys.argv[3],
                sys.argv[4]
            )
            print(f"OK: {result['stage']}")
            print(f"PROVENANCE REF: {result['provenance_ref']}")

        elif cmd == "paid":
            print("BLOCKED: direct PAID command is disabled.")
            print("PAID may only be established through TreasuryController")
            print("after Evidence + Provenance + TrustedGold verification.")
            sys.exit(2)

        elif cmd == "act":
            try:
                path = generate_signed_act(sys.argv[2])
                print(f"OK: ACT CREATED: {path}")
                print(path.read_text(encoding="utf-8"))
            except ActGenerationBlocked as e:
                print(f"BLOCKED: {e}")
                sys.exit(2)

        elif cmd == "gold":
            try:
                result = verify_gold(sys.argv[2], sys.argv[3])
                print("OK: GOLD POLICY PASSED")
                print(f"ORDER: {result['order_id']}")
                print(f"SOURCE: {result['source']}")
                print(f"VERIFIER: {result['verifier']}")
            except GoldGateBlocked as e:
                print(f"BLOCKED: {e}")
                sys.exit(2)

        elif cmd == "log":
            with get_conn() as conn:
                rows = conn.execute("""
                    SELECT timestamp, old_stage, new_stage, actor, reason
                    FROM audit_log
                    WHERE order_id=?
                    ORDER BY id
                """, (sys.argv[2],)).fetchall()

            for r in rows:
                print(
                    f"[{r['timestamp']}] "
                    f"{r['old_stage']} -> {r['new_stage']} | "
                    f"{r['actor']} | {r['reason']}"
                )

        else:
            usage()

    except (IndexError, ValueError) as e:
        print(f"ERROR: invalid arguments: {e}")
        usage()
        sys.exit(2)

    except Exception as e:
        print(f"BLOCKED: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
