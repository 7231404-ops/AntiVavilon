# A18 TELEGRAM MASTER REGISTRY v1.0

**Generated:** 2026-08-04
**Mode:** SAFE / OWNERSHIP REGISTRATION
**Policy:** No active service stopped. No source files deleted.

## 1. CANONICAL SYSTEM BOT

### telegram_core.py

- STATUS: ACTIVE
- ROLE: CANONICAL_SYSTEM_BOT
- OWNER: a18-system-bot
- SUPERVISOR: runit
- POLLING: dp.start_polling(bot)
- TOKEN INPUT: BOT_TOKEN
- TOKEN SOURCE: .env.dispatcher

### RUNIT TOKEN MAPPING

TELEGRAM_BOT_TOKEN
    ->
export BOT_TOKEN="$TELEGRAM_BOT_TOKEN"
    ->
telegram_core.py
    ->
dp.start_polling(bot)

## 2. SPECIALIZED BOTS

### a18_sales_bot.py

- STATUS: SPECIALIZED
- ROLE: SALES_BOT
- POLLING: YES
- TOKEN: API_TOKEN
- ACTIVE RUNIT OWNER: NOT FOUND
- ACTION: REVIEW BEFORE FREEZE

### app/a18_sales_bot.py

- STATUS: SPECIALIZED_DUPLICATE
- ROLE: SALES_BOT_APP
- POLLING: YES
- TOKEN: BOT_TOKEN
- ACTIVE RUNIT OWNER: NOT FOUND
- ACTION: REVIEW BEFORE FREEZE

### depo_bot.py

- STATUS: SPECIALIZED
- ROLE: DEPOT_BOT
- POLLING: YES
- TOKEN: API_TOKEN
- ACTIVE RUNIT OWNER: NOT FOUND
- ACTION: REVIEW BEFORE FREEZE

## 3. FROZEN LEGACY

### bot.py

- STATUS: FROZEN
- ROLE: LEGACY_BOT
- POLLING: dp.start_polling(bot)
- TOKEN: BOT_TOKEN
- RISK: HIGH

Reason: uses the same environment variable name as the canonical bot.

### main_bot.py

- STATUS: FROZEN
- ROLE: LEGACY_MULTIBOT_DISPATCHER
- POLLING: getUpdates
- TOKEN: A18_SYSTEMS_BOT_TOKEN
- RISK: HIGH

Reason: legacy direct Telegram API polling. Must not be started until token ownership is verified.

### andon_bot_worker_v2.py

- STATUS: FROZEN
- ROLE: LEGACY_ANDON_BOT
- POLLING: bot.infinity_polling()
- TOKEN: A18_BOT_TOKEN
- ACTIVE RUNIT OWNER: NOT FOUND
- RISK: MEDIUM

## 4. ARCHIVED CODE

### backups/**

- STATUS: ARCHIVED
- ROLE: HISTORICAL_CODE
- EXECUTION: FORBIDDEN

## 5. CURRENT RUNIT OWNERSHIP

### a18-system-bot

- STATUS: RUNNING
- OWNER: telegram_core.py
- POLLING: YES
- CANONICAL: YES

### a18-web-leads

- STATUS: RUNNING
- ROLE: WEB LEADS / HTTP
- TELEGRAM POLLING OWNER: NO

### a18-web-leads-tunnel

- STATUS: DOWN
- ROLE: TUNNEL
- TELEGRAM POLLING OWNER: NO

## 6. 409 CONFLICT HISTORY

Historical logs show repeated Telegram API 409 Conflict errors between:

2026-08-01 18:11
and
2026-08-01 18:37

Current audit:

- ACTIVE_CORE_COUNT: 1
- RUNIT_SERVICE: PASS

## 7. CANONICAL OWNERSHIP POLICY

1. One Telegram bot token must have exactly one active polling owner.
2. telegram_core.py is the canonical polling owner for the A18 System Bot.
3. a18-system-bot is the canonical supervisor.
4. Legacy polling scripts must not be started manually without token verification.
5. backups/** are archive-only.
6. Specialized bots may remain active only with their own Telegram bot token.

## 8. MASTER STATUS

CANONICAL:
- telegram_core.py
- a18-system-bot

SPECIALIZED:
- a18_sales_bot.py
- app/a18_sales_bot.py
- depo_bot.py

FROZEN:
- bot.py
- main_bot.py
- andon_bot_worker_v2.py

ARCHIVED:
- backups/**

## 9. FINAL VERDICT

TELEGRAM_CANONICAL_OWNER = telegram_core.py
TELEGRAM_SERVICE_OWNER   = a18-system-bot
ACTIVE_POLLING_COUNT     = 1
RUNIT_STATUS             = PASS
OWNERSHIP_MODEL          = STABLE
LEGACY_RISK              = CONTROLLED
SPECIALIZED_BOTS         = REVIEW_REQUIRED

This registry does not delete, rename, disable, or modify source files.
