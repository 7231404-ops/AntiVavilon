# AntiVavilon (Citadel A18)

**Deterministic Edge-Automation, Cryptographic Audit & AI Guardrails Framework**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](#quick-start)
[![Runtime: Linux / Termux + runit](https://img.shields.io/badge/Runtime-ARM64%20%2F%20Linux%20%2F%20Termux-orange.svg)](#architecture)

AntiVavilon (Citadel A18) is an open-source, offline-first automation and deterministic guardrail runtime engineered to operate autonomously on resource-constrained ARM64/Linux and Android/Termux edge nodes under `runit` process supervision.

## Core Capabilities

1. **Deterministic Guardrails & Execution Gates (`gatekeeper.py`, `scripts/a18_guard.py`, `a18_auth_qr_gate.py`)**: Separates LLM intent generation from state-mutating operations via gate checks and policy enforcement before modifying local state.
2. **Cryptographic Evidence & Attestation (`a18_audit.py`, `scripts/attest_node.py`, `scripts/merkle.py`, `scripts/verify_chain.py`)**: Records operational events and state transitions into local SQLite databases paired with SHA-256 hashes and Merkle-chain verification utilities.
3. **Self-Healing Supervision (`a18_watchdog.sh`, `a18_auto_healer.py`, `a18_battery_guard.py`, `mesh_watchdog_v4.py`)**: Continuous daemon supervision via `runit`, automatic service recovery, battery protection, and health reporting (`scripts/node_health_check.sh`).
4. **Offline-First Commercial & Bot Bridges (`a18_payment_gate.py`, `kaspi_webhook.py`, `a18_control_bot.py`, `scripts/openai_gateway.py`)**: Local transactional queuing for payment webhooks, fiscal receipt outbox processing (`ofd_queue`), PDF act generation, and environment-configured Telegram gateways.

## Repository Layout

- `a18.py`, `a18.sh` — Main CLI entrypoints and runtime orchestration.
- `gatekeeper.py`, `scripts/a18_guard.py` — Execution policy gates and request validation.
- `a18_audit.py`, `scripts/merkle.py`, `scripts/verify_chain.py` — SHA-256 evidence hashing and ledger verification.
- `a18_watchdog.sh`, `a18_auto_healer.py`, `a18_battery_guard.py` — Node resilience, battery monitoring, and daemon recovery.
- `a18_control_bot.py`, `scripts/dispatch_shorts_tg.py`, `scripts/openai_gateway.py` — Bot control plane and LLM API gateway.
- `service/` — `runit` supervision definitions for background web and gatekeeper daemons.

## Quick Start

```bash
git clone [https://github.com/7231404-ops/AntiVavilon.git](https://github.com/7231404-ops/AntiVavilon.git)
cd AntiVavilon
export TELEGRAM_BOT_TOKEN="your_telegram_bot_token"
export OPENAI_API_KEY="your_openai_api_key"
bash scripts/node_health_check.sh
python3 scripts/a18_core_release_verify.py
```

## Security & License

- Secrets are loaded at runtime from environment variables or local gitignored files (`data/bot_token.txt`, `config/.telegram.env`).
- Runtime databases (`.db`, `.sqlite`), logs (`.log`), and session artifacts (`.session`) are excluded via `.gitignore`.
- Released under the [MIT License](LICENSE).
