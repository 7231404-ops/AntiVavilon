#!/data/data/com.termux/files/usr/bin/bash
# ==============================================================================
# A18 STARTER KIT: Сборка суверенного узла (Вектор: 0+0=1)
# ==============================================================================
set -e
BASE="$HOME/AntiVavilon"
mkdir -p "$BASE"/{commercial/safety,modules/a18_core/verification,modules/a18_market_validation/authority/keys,data/snapshots,backups,logs,docs,assets/seal,scripts}

echo "[*] Генерация ключа Authority (32 bytes)..."
[ ! -f "$BASE/modules/a18_market_validation/authority/keys/secret_key.bin" ] && \
  openssl rand 32 > "$BASE/modules/a18_market_validation/authority/keys/secret_key.bin"
chmod 600 "$BASE/modules/a18_market_validation/authority/keys/secret_key.bin"

echo "[*] Инициализация БД SQLite WAL..."
sqlite3 "$BASE/antivavilon.db" "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;"

echo "[✔] Каталоги и криптографический якорь готовы."
