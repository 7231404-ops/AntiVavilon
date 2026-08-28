#!/usr/bin/env python3
"""A18 quick health: processes + evidence chain + tunnel URL"""

import os
import sys
import subprocess

BASE = "/data/data/com.termux/files/home/AntiVavilon"
sys.path.insert(0, os.path.join(BASE, "core"))

def proc_alive(name: str) -> bool:
    try:
        r = subprocess.run(["pgrep", "-f", name], capture_output=True, text=True)
        return r.returncode == 0 and bool(r.stdout.strip())
    except Exception:
        return False

def tunnel_url() -> str:
    log = os.path.join(BASE, "data", "tunnel.log")
    if not os.path.exists(log):
        return "нет лога"
    try:
        with open(log, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        for line in reversed(lines):
            if "trycloudflare.com" in line:
                import re
                m = re.search(r"https://[^\s]+trycloudflare\.com", line)
                if m:
                    return m.group(0)
    except Exception:
        pass
    return "не найден"

def evidence_status():
    try:
        from a18_evidence_protocol import verify_ledger_integrity
        return verify_ledger_integrity()
    except Exception as e:
        return {"status": f"ERROR: {e}"}

def main():
    bot = proc_alive("bot_farm_engine.py")
    wh = proc_alive("kaspi_webhook.py")
    cf = proc_alive("cloudflared")
    ev = evidence_status()
    url = tunnel_url()

    print("=== A18 HEALTH ===")
    print(f"Bot:      {'OK' if bot else 'DOWN'}")
    print(f"Webhook:  {'OK' if wh else 'DOWN'}")
    print(f"Tunnel:   {'OK' if cf else 'DOWN'}")
    print(f"Webhook URL: {url}")
    print(f"Evidence: {ev.get('status')} | blocks={ev.get('total_blocks', 0)}")
    if ev.get("latest_merkle_root"):
        print(f"Merkle:   {ev['latest_merkle_root'][:40]}...")
    print("==================")

    # exit code для cron: 0 только если критичное живо
    if bot and wh:
        sys.exit(0)
    sys.exit(1)

if __name__ == "__main__":
    main()
