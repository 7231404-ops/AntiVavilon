#!/data/data/com.termux/files/usr/bin/bash
cd ~/AntiVavilon/utopia

# Проверяем доступность PostgreSQL
if ! pg_isready -h 127.0.0.1 -p 5432 -d utopia_db >/dev/null 2>&1; then
    echo "Запуск PostgreSQL..."
    pg_ctl -D "$PREFIX/var/lib/postgresql" -l "$HOME/AntiVavilon/logs/postgres.log" start
    sleep 2
fi

# Экспорт обязательных переменных конфигурации
export UTOPIA_DATABASE_URL="postgres://$(whoami)@127.0.0.1:5432/utopia_db?sslmode=disable"
export UTOPIA_MIGRATION_URL="$UTOPIA_DATABASE_URL"
export DATABASE_URL="$UTOPIA_DATABASE_URL"
export UTOPIA_HOST="127.0.0.1"
export UTOPIA_PORT="8070"
export RUST_LOG="info"

echo "Запуск Utopia Server [127.0.0.1:8070]..."
exec ./target/release/utopia-server
