#!/data/data/com.termux/files/usr/bin/bash
# Защита от сна Android
termux-wake-lock 2>/dev/null || true

# Атомарный single-instance lock
# Termux: /tmp недоступен, используем $TMPDIR (обычно /data/data/com.termux/files/usr/tmp)
LOCK_FILE="${TMPDIR:-$HOME}/.a18_node.lock"
exec 9>"$LOCK_FILE" || { echo "[-] Не удалось открыть lock: $LOCK_FILE"; exit 1; }
if ! flock -n 9; then
  echo "[i] Супервизор Citadel A18 уже запущен (lock: $LOCK_FILE). Выход."
  exit 0
fi
cd ~/AntiVavilon

# Мягкая остановка старых процессов (SIGTERM)
pkill -15 -f "telegram_tch20_v2/poller.py" 2>/dev/null
pkill -15 -f "tg_remote_control.py" 2>/dev/null
pkill -15 -f "telegram_dispatch" 2>/dev/null
sleep 2

# Принудительная зачистка зависших хвостов (SIGKILL fallback)
pkill -9 -f "telegram_tch20_v2/poller.py" 2>/dev/null
pkill -9 -f "tg_remote_control.py" 2>/dev/null
pkill -9 -f "telegram_dispatch" 2>/dev/null

if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

# Fail-fast: без токена poller упадёт, супервизор зациклит рестарты
if [ ! -f .env ] || ! grep -q "^TELEGRAM_BOT_TOKEN=" .env; then
  echo "[-] .env без TELEGRAM_BOT_TOKEN — выход." >&2
  exit 1
fi
TOKLEN=$(grep "^TELEGRAM_BOT_TOKEN=" .env | head -1 | cut -d= -f2- | tr -d "\r\n" | wc -c)
if [ "$TOKLEN" -lt 40 ]; then
  echo "[-] TELEGRAM_BOT_TOKEN слишком короткий ($TOKLEN) — выход." >&2
  exit 1
fi
echo "[+] TELEGRAM_BOT_TOKEN найден (len=$TOKLEN)"

# Сброс веб-хука без потери накопившихся сообщений
if [ -n "${TELEGRAM_BOT_TOKEN:-}" ]; then
  curl -s --max-time 10 --retry 1 "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/deleteWebhook" > /dev/null || echo "[!] deleteWebhook не удался (продолжаем)" >&2
else
  echo "[!] TELEGRAM_BOT_TOKEN не задан — пропускаем deleteWebhook" >&2
fi

echo "[+] Запуск супервизора Citadel A18 Node Kostanay..."
while true; do
  python3 -u tch20_v2/telegram_tch20_v2/poller.py >> logs/poller.log 2>&1 9>&- &
  POLLER_PID=$!
  echo "[+] Citadel A18 Poller запущен! PID: $POLLER_PID | Инвариант: 0 + 0 = 1"
  wait $POLLER_PID
  EXIT_CODE=$?
  echo "[!] [$(date '+%Y-%m-%d %H:%M:%S')] Poller аварийно завершился (код: $EXIT_CODE). Рестарт через 3 сек..." >> logs/poller.log
  sleep 3
done
