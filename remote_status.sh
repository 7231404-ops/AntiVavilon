#!/data/data/com.termux/files/usr/bin/bash
DIR="$HOME/AntiVavilon"
cd "$DIR" || exit 1

echo "=================================================="
echo "      ПУЛЬТ УПРАВЛЕНИЯ УЗЛОМ ANTIVAVILON (HEALER)"
echo "=================================================="
echo -n "Время проверки: "; date "+%Y-%m-%d %H:%M:%S"
echo ""

echo "--- 1. СТАТУС И САМОИСЦЕЛЕНИЕ ПРОЦЕССОВ ---"

# 1. Cloudflared Tunnel
CF_PID=$(pgrep -f "cloudflared tunnel run" | head -n 1)
if [ -n "$CF_PID" ]; then
    echo -e "[ONLINE]  PID $CF_PID \t- cloudflared"
else
    echo -e "[OFFLINE] \t\t- cloudflared -> ВОССТАНОВЛЕНИЕ..."
    nohup cloudflared tunnel run a18-prod > logs/tunnel.log 2>&1 &
    sleep 1
    echo -e "[RESTORED] PID $(pgrep -f 'cloudflared tunnel run' | head -n 1) \t- cloudflared"
fi

# 2. Sheriff Controller
SHERIFF_PID=$(pgrep -f "sheriff_controller.py" | head -n 1)
if [ -n "$SHERIFF_PID" ]; then
    echo -e "[ONLINE]  PID $SHERIFF_PID \t- sheriff_controller.py"
else
    echo -e "[OFFLINE] \t\t- sheriff_controller.py -> ВОССТАНОВЛЕНИЕ..."
    nohup python3 sheriff_controller.py > logs/sheriff.log 2>&1 &
    sleep 1
    echo -e "[RESTORED] PID $(pgrep -f 'sheriff_controller.py' | head -n 1) \t- sheriff_controller.py"
fi

# 3. Kaspi Gateway
GATE_PID=$(pgrep -f "scripts/kaspi_gate.py" | head -n 1)
if [ -n "$GATE_PID" ]; then
    echo -e "[ONLINE]  PID $GATE_PID \t- kaspi_gate.py"
else
    echo -e "[OFFLINE] \t\t- kaspi_gate.py -> ВОССТАНОВЛЕНИЕ..."
    nohup python3 -u scripts/kaspi_gate.py > logs/kaspi_gate.log 2>&1 &
    sleep 1
    echo -e "[RESTORED] PID $(pgrep -f 'scripts/kaspi_gate.py' | head -n 1) \t- kaspi_gate.py"
fi

# 4. Cron Daemon
CRON_PID=$(pgrep crond | head -n 1)
if [ -n "$CRON_PID" ]; then
    echo -e "[ONLINE]  PID $CRON_PID \t- crond"
else
    echo -e "[OFFLINE] \t\t- crond -> ВОССТАНОВЛЕНИЕ..."
    crond
    sleep 1
    echo -e "[RESTORED] PID $(pgrep crond | head -n 1) \t- crond"
fi

# 5. Telegram Remote Bot
BOT_PID=$(pgrep -f "scripts/telegram_bot.py" | head -n 1)
if [ -n "$BOT_PID" ]; then
    echo -e "[ONLINE]  PID $BOT_PID \t- telegram_bot.py"
else
    echo -e "[OFFLINE] \t\t- telegram_bot.py -> ВОССТАНОВЛЕНИЕ..."
    nohup python3 -u scripts/telegram_bot.py > logs/telegram_bot.log 2>&1 &
    sleep 1
    echo -e "[RESTORED] PID $(pgrep -f 'scripts/telegram_bot.py' | head -n 1) \t- telegram_bot.py"
fi
echo ""

echo "--- 2. СВОДКА КАЗНЫ (antivavilon.db) ---"
python3 -c "
import sqlite3
from pathlib import Path
db = Path.home() / 'AntiVavilon' / 'antivavilon.db'
if db.exists():
    with sqlite3.connect(db) as conn:
        cur = conn.cursor()
        paid = cur.execute('SELECT COUNT(*), SUM(price) FROM commercial_artifacts WHERE status = \"PAID\"').fetchone()
        unpaid = cur.execute('SELECT COUNT(*) FROM commercial_artifacts WHERE status = \"ISSUED_UNPAID\"').fetchone()[0]
        print(f'Запечатано (PAID)   : {paid[0]} шт. | Сумма: {paid[1] or 0} KZT')
        print(f'Ожидают оплаты     : {unpaid} шт.')
else:
    print('[!] База antivavilon.db не найдена')
"
echo ""

echo "--- 3. ПОСЛЕДНИЕ СЕРТИФИКАТЫ ---"
ls -lh data/certificates/*.svg 2>/dev/null | tail -n 4 | awk '{print $9, "(" $5 ")"}'
echo ""

echo "--- 4. ПОСЛЕДНИЕ СОБЫТИЯ ШЛЮЗА ---"
tail -n 5 logs/kaspi_gate.log 2>/dev/null
echo "=================================================="
