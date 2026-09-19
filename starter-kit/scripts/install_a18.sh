#!/data/data/com.termux/files/usr/bin/bash
# A18 KOSTANAY CORE INSTALLER (0+0=1)
set -e
TARGET="$HOME/AntiVavilon"

echo "[*] Развертывание суверенного узла A18 в $TARGET..."
mkdir -p "$TARGET"/{scripts,logs,backups,assets/certificates,commercial/gateway,commercial/slavic_matrix}

# Инициализация пустой базы SQLite WAL, если не существует
if [ ! -f "$TARGET/antivavilon.db" ]; then
  sqlite3 "$TARGET/antivavilon.db" << 'SQL'
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS commercial_artifacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client TEXT NOT NULL,
    price INTEGER NOT NULL,
    seal TEXT UNIQUE NOT NULL,
    data TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'ISSUED_UNPAID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
SQL
  echo "[✔] antivavilon.db инициализирована в режиме WAL."
fi

chmod +x "$TARGET"/scripts/*.sh 2>/dev/null || true
echo "[✔] Узел A18 развернут. Скопируйте боевые скрипты и запустите remote_bot.py."
