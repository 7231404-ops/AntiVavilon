#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
BACKUP_DIR="$BASE_DIR/backups/cold_vault"
cd "$BACKUP_DIR" 2>/dev/null || { echo "[-] [FAIL] Нет доступа к $BACKUP_DIR" >&2; exit 1; }
TEST_DIR="$BACKUP_DIR/test_restore"

LATEST_ARCHIVE=$(ls -1t "$BACKUP_DIR"/cold_vault_*.tar.gz 2>/dev/null | head -n 1 || true)

if [ -z "$LATEST_ARCHIVE" ]; then
    echo "[-] [FAIL] Нет архивов для верификации в $BACKUP_DIR" >&2
    exit 1
fi

echo "[*] Тестирование последнего бэкапа: $(basename "$LATEST_ARCHIVE")"

# 1. Проверка контрольной суммы
if [ -f "$LATEST_ARCHIVE.sha256" ]; then
    sha256sum -c "$LATEST_ARCHIVE.sha256"
else
    echo "[-] [WARN] Отдельный .sha256 файл не найден, проверка хэша пропущена"
fi

# 2. Развертывание в тестовую песочницу
rm -rf "$TEST_DIR"
mkdir -p "$TEST_DIR"
tar -xzf "$LATEST_ARCHIVE" -C "$TEST_DIR"

# 3. Честный PRAGMA integrity_check для каждой SQLite базы
echo -n "[*] Проверка state.db: "
CHECK_STATE=$(sqlite3 "$TEST_DIR/state.db" "PRAGMA integrity_check;" 2>&1)
if [ "$CHECK_STATE" = "ok" ]; then
    echo "OK (целостность 100%)"
else
    echo "FAIL: $CHECK_STATE" >&2
    rm -rf "$TEST_DIR"
    exit 1
fi

echo -n "[*] Проверка tch20_ledger.db: "
CHECK_LEDGER=$(sqlite3 "$TEST_DIR/tch20_ledger.db" "PRAGMA integrity_check;" 2>&1)
if [ "$CHECK_LEDGER" = "ok" ]; then
    echo "OK (целостность 100%)"
else
    echo "FAIL: $CHECK_LEDGER" >&2
    rm -rf "$TEST_DIR"
    exit 1
fi

# Очистка песочницы
rm -rf "$TEST_DIR"
echo "[+] Верификация успешна: базы восстанавливаемы и функциональны."
