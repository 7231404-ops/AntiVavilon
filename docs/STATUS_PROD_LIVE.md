# AntiVavilon — PROD LIVE 2026-09-02

**Tunnel:** a18-prod 08397d2b-9307-4b38-86a0-a39cbe838309
**Status:** LIVE Wed Sep 2 11:08:43 +05 2026
**Check:** OK / OK / 1 / 1

- https://a18.a18.systems — A18.Interface 0.2.2 + HID keyboard/mouse
- https://api.a18.systems — AntiVavilon Autonomous Mesh (AI Gateway 9005)

**Supervisor:** supervisor.sh watches a18-prod only
**Zombie purge:** a18-hub, f14d91cf, trycloudflare removed

**Freeze:** v0.2.2 — do not touch prod for 24h to show uptime.

**Demo:**
1. Open https://a18.a18.systems
2. Click terminal -> type -> keyboard works
3. curl https://api.a18.systems/ -> {"status":"AntiVavilon Autonomous Mesh Active"}
