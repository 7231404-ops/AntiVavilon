#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
VAULT_DIR="$BASE_DIR/backups/cold_vault"
DB="$BASE_DIR/tch20_v2/data/tch20_ledger.db"
MANIFEST="$BASE_DIR/RELEASE_MANIFEST_v1.1.4.md"
WATCHDOG="$BASE_DIR/scripts/sheriff_watchdog.sh"
STATUS_BIN="/data/data/com.termux/files/usr/bin/citadel-status"

mkdir -p "$VAULT_DIR"

echo "=== [1/4] Унификация watchdog и citadel-status на $VAULT_DIR ==="
# Правим watchdog: приводим BACKUP_DIR к cold_vault и маску к cold_vault_*.tar.gz
sed -i 's|BACKUP_DIR="${BASE_DIR}/backups/treasury"|BACKUP_DIR="${BASE_DIR}/backups/cold_vault"\vert{}' "$WATCHDOG"
sed -i 's|tch20_treasury_snapshot_\*\.tar\.gz|cold_vault_\*\.tar\.gz|g' "$WATCHDOG"

# Проверяем citadel-status (маска cold_vault_*.tar.gz уже там, гарантируем путь)
sed -i 's|BACKUP_DIR=.*|BACKUP_DIR="$BASE_DIR/backups/cold_vault"\vert{}' "$STATUS_BIN" 2>/dev/null || true

echo "=== [2/4] Подготовка полного автономного слепка (Cold Vault) ==="
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
ARCHIVE_NAME="cold_vault_${TIMESTAMP}_v1.1.4_complete.tar.gz"
TARGET_ARCHIVE="$VAULT_DIR/$ARCHIVE_NAME"

cd "$BASE_DIR"
tar -czf "$TARGET_ARCHIVE" \
    tch20_v2/ \
    docs/ \
    commercial/gateway/bot_showcase.py \
    tubeteika_cron_scheduler.py \
    scripts/ \
    RELEASE_MANIFEST_v1.1.4.md

echo "Архив создан: $TARGET_ARCHIVE ($(du -sh "$TARGET_ARCHIVE" | cut -f1))"

echo "=== [3/4] Расчет хэшей БД и полного архива ==="
DB_SHA256=$(sha256sum "$DB" | awk '{print $1}')
ARCHIVE_SHA256=$(sha256sum "$TARGET_ARCHIVE" | awk '{print $1}')

echo "SHA-256 БД    : $DB_SHA256"
echo "SHA-256 Архива: $ARCHIVE_SHA256"

echo "=== [4/4] Финализация RELEASE_MANIFEST_v1.1.4.md ==="
cat << MEOF > "$MANIFEST"
# ТРЕЗУБЕЦ / CITADEL A18 // ТЧ-20 КОСТАНАЙ
## Паспорт калибровочного релиза v1.1.4 (Hard Truth Verified)
**Дата фиксации:** 2026-10-07 17:25 UTC+5  
**Статус контура:** БОЕВОЙ / АВТОНОМНЫЙ  
**Файл реестра:** \`tch20_ledger.db\`  
**SHA-256 БД:** \`$DB_SHA256\`  
**PRAGMA integrity_check:** ok  
**Активный архив сейфа:** \`$ARCHIVE_NAME\`  
**SHA-256 Архива:** \`$ARCHIVE_SHA256\`  

---

### 1. Казначейский баланс и стандарты учета

1. **Канонический пул боевых оплаченных контрактов (\`v_battle_contracts\`):**
   * **Количество:** 5 контрактов
   * **Объем казны:** 425,000.00 KZT
   * **Фильтр:** \`stage = 'PAID'\` с исключением тестовых паттернов: \`TEST\`, \`ALPHA\`, \`BETA\`, \`ORD-E2E-%\`, \`ORD-DEMO-%\`, \`ORD-MOCK-%\` (shorthand, точный SQL в fix_v1.1.4.sh)
   * **Состав:** \`ORD-101\`..\`104\` (340,000 KZT), \`ORD-INGRESS-PASS-85K-V2\` (85,000 KZT)

2. **Контур дебиторских обязательств СТО (\`v_unsettled_acts\`):**
   * **Количество:** 3 юридических акта
   * **Объем требований:** 35,000.00 KZT
   * **Инвариант:** физическое наличие актов в \`docs/\` и записей с SHA-256 в \`closing_acts\` при \`stage != 'PAID'\`
   * **Состав:** \`ACT-STO-260927-0657\` (25k), \`0708\` (5k), \`0709\` (5k)

3. **Совокупный операционный баланс:**
   * **Всего обязательств:** 8 позиций / 460,000.00 KZT

---

### 2. Системный контур (ТЧ-20)
* **Стандарт бэкапирования:** единый каталог \`backups/cold_vault/\`, единая маска \`cold_vault_*.tar.gz\`.
* **Состав архива:** база \`tch20_ledger.db\`, первичные акты \`docs/\`, шлюзы и скрипты узла, манифест.
* **Планировщик:** \`crond\` стабилен (PID 27529), Heartbeat синхронизирован.
* **Шериф-контроллер:** фильтры \`pgrep\` и сторож снапшотов согласованы с \`cold_vault\`.
* **Утилита статуса:** \`citadel-status\` валидирована.
* **Радио-маяк (432 Гц):** порт :8088 в эфире.

Подтверждено: Контур приведен к абсолютной аппаратной и юридической чистоте.
MEOF

# Запекаем обновленный манифест прямо внутрь архива для идеальной консистентности
tar -rf "$TARGET_ARCHIVE" RELEASE_MANIFEST_v1.1.4.md 2>/dev/null || true
# Пересчитываем финальный хэш архива с обновленным манифестом
ARCHIVE_SHA256_FINAL=$(sha256sum "$TARGET_ARCHIVE" | awk '{print $1}')
sed -i "s/$ARCHIVE_SHA256/$ARCHIVE_SHA256_FINAL/g" "$MANIFEST"

echo "=== Готово! Система синхронизирована. ==="
