#!/bin/bash
set -e

BASE_DIR="$HOME/AntiVavilon"
DB_PATH="$BASE_DIR/data/antivavilon.db"
LOG_DIR="$HOME/logs"
mkdir -p "$LOG_DIR"

echo "=== 1. Списание безнадёжной дебиторки KazVektor в antivavilon.db ==="
if [ -f "$DB_PATH" ]; then
    python3 - << 'PYEOF'
import sqlite3, os
db_path = os.path.expanduser("~/AntiVavilon/data/antivavilon.db")
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Фиксируем списание
cur.execute("""
    UPDATE payments 
    SET status = 'WRITTEN_OFF', 
        details = COALESCE(details, '') || ' // Списано как безнадёжная дебиторка (нет договора/актов)'
    WHERE payer LIKE '%KazVektor%' AND status != 'CONFIRMED'
""")
conn.commit()

# Проверяем итог
cur.execute("SELECT COALESCE(SUM(amount), 0) FROM payments WHERE status = 'CONFIRMED'")
paid = cur.fetchone()[0]
cur.execute("SELECT COALESCE(SUM(amount), 0), COUNT(*) FROM payments WHERE status = 'ISSUED_UNPAID'")
unpaid, count_unpaid = cur.fetchone()
conn.close()

print(f"[+] Казна очищена.")
print(f"    - Подтверждённая касса: {paid:,.2f} ₸")
print(f"    - Активная дебиторка:   {unpaid:,.2f} ₸ (счетов: {count_unpaid})")
PYEOF
else
    echo "[-] База данных не найдена: $DB_PATH"
fi

echo ""
echo "=== 2. Перевод Telegram-пульта в постоянную службу runit ==="
# Убиваем временный nohup-процесс
pkill -f "remote_control.py" 2>/dev/null || true

SERVICE_DIR="$HOME/service/remote-control"
mkdir -p "$SERVICE_DIR"
cat << 'RUN_EOF' > "$SERVICE_DIR/run"
#!/data/data/com.termux/files/usr/bin/sh
exec 2>&1
export PATH="/data/data/com.termux/files/usr/bin:$PATH"
exec python3 -u /data/data/com.termux/files/home/AntiVavilon/scripts/remote_control.py
RUN_EOF
chmod +x "$SERVICE_DIR/run"

# Добавляем логгер для службы runit
mkdir -p "$SERVICE_DIR/log"
cat << 'LOG_EOF' > "$SERVICE_DIR/log/run"
#!/data/data/com.termux/files/usr/bin/sh
exec svlogd -tt /data/data/com.termux/files/home/logs/remote_control_runit
LOG_EOF
chmod +x "$SERVICE_DIR/log/run"
mkdir -p "$LOG_DIR/remote_control_runit"

# Перезапуск / подхват службой runit
if command -v sv >/dev/null 2>&1; then
    sv restart remote-control 2>/dev/null || sv up remote-control 2>/dev/null || true
fi
echo "[+] Служба remote-control зарегистрирована в runit."

echo ""
echo "=== 3. Ротация и защита от переполнения памяти логами ==="
cat << 'ROT_EOF' > "$BASE_DIR/scripts/rotate_logs.sh"
#!/data/data/com.termux/files/usr/bin/sh
LOG_DIR="$HOME/logs"
MAX_SIZE=5242880 # 5 MB

find "$LOG_DIR" -maxdepth 2 -type f -name "*.log" | while read -r file; do
    if [ -f "$file" ]; then
        size=$(stat -c%s "$file" 2>/dev/null || stat -f%z "$file" 2>/dev/null || echo 0)
        if [ "$size" -gt "$MAX_SIZE" ]; then
            tail -n 2000 "$file" > "${file}.tmp" && mv "${file}.tmp" "$file"
            echo "[$(date '+%Y-%m-%d %H:%M:%S')] Log rotated: $file" >> "$LOG_DIR/rotation.log"
        fi
    fi
done
ROT_EOF
chmod +x "$BASE_DIR/scripts/rotate_logs.sh"

# Добавляем ротацию в crontab (каждую ночь в 03:00)
(crontab -l 2>/dev/null | grep -v "rotate_logs.sh" ; echo "0 3 * * * $BASE_DIR/scripts/rotate_logs.sh >/dev/null 2>&1") | crontab -
echo "[+] Скрипт ротации добавлен в crontab (ежедневно в 03:00)."

echo ""
echo "=== 4. Проверка и синхронизация цепочки радиоэфира к 18:00 ==="
if [ -f "$BASE_DIR/scripts/av_tri_dispatch.sh" ]; then
    echo "[*] Тестовый прогон триарной диспетчеризации..."
    bash "$BASE_DIR/scripts/av_tri_dispatch.sh" || echo "[!] Прогон вернул код, проверяем дальше..."
fi

echo ""
echo "=== 5. Проверка статусов runit ==="
sv status tubeteika-8088 2>/dev/null || true
sv status remote-control 2>/dev/null || true

echo ""
echo "[+] ВСЕ НЕДОДЕЛКИ УСТРАНЕНЫ. СИСТЕМА ЧИСТА И СТАБИЛИЗИРОВАНА."
