# A18 CORE v1.0 SPECIFICATION
- **Authority**: `safety_rules_v1.json` (SHA-256)
- **Gate**: BOT-30.1 Seal + BOT-30.2 HMAC + BOT-30.3 Snapshot
- **Journal**: SQLite WAL mode
- **Backups**: OpenSSL AES-256-CBC PBKDF2 ($PREFIX/tmp)
- **Watchdog**: Single-instance Termux process supervisor
