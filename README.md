# AntiVavilon (Citadel A18)

AntiVavilon is an open-source collection of Python modules, shell utilities, and
prototypes for local-first automation, evidence handling, and edge workloads.
It is intended for Linux environments, including Android devices running
Termux where the individual component's dependencies permit. Cloud services
are used by some integrations, but are not required by every component.

The repository contains projects at different stages of development. Treat
each module according to its own documentation and tests; this README
describes representative components, not a guarantee that every integration
is production-ready.

## What is here

- **Evidence verification core** (`modules/a18_verification_core/`): evaluates
  claims against supplied evidence, records a SHA-256 hash of evidence content,
  and distinguishes unverified claims, independently marked evidence, and
  cases requiring human review.
- **Gumroad webhook receiver prototype** (`gumroad_ping_v2.py`): a local
  integration for receiving sale events and optional Telegram notifications.
- **Automation and integrations**: Python and shell components for monitoring,
  watchdogs, messaging, CRM, and other domain-specific workflows. See the
  relevant module directories for their implementation and current status.

## Requirements

- Python 3 for the Python components.
- Additional dependencies vary by module; see its local documentation or
  `requirements.txt`.
- Termux/runit-specific service scripts require a compatible Android/Termux
  environment and are not necessary for using the Python verification core.

## Quick start

Run the focused verification-core tests from the repository root:

```bash
python -m pip install pytest
python -m pytest modules/a18_verification_core/tests/
```

The Gumroad receiver prototype listens on `127.0.0.1` by default and supports
optional configuration from environment variables or `config/gumroad.env`.
Keep credentials in environment variables or a local configuration file
excluded from version control; never commit secret values. The receiver does
not verify provider webhook signatures and should not be exposed directly to
the public internet.

## Scope and security notes

The verification core hashes evidence content and applies a small set of
deterministic status rules. A hash alone is not a digital signature, proof of
evidence origin, or an append-only audit log. The current core does not itself
provide LLM isolation, role-based authorization, or a general-purpose policy
engine.

Likewise, individual scripts may have different security and reliability
properties. Review the code, configuration, and tests for a component before
deploying it with sensitive data or in a production environment.

## License

This project is distributed under the [MIT License](LICENSE).
