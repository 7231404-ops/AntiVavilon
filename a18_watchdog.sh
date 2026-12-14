#!/data/data/com.termux/files/usr/bin/bash
ROOT="$HOME/AntiVavilon"
LOG="$ROOT/logs/control_bot.log"
mkdir -p "$ROOT/logs"

# 1. Контроль основного бота управления
PIDS=($(pgrep -f "a18_control_bot.py"))

if [ ${#PIDS[@]} -eq 0 ]; then
    termux-wake-lock 2>/dev/null
    setsid python3 "$ROOT/a18_control_bot.py" >> "$LOG" 2>&1 < /dev/null &
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WATCHDOG: Бот перезапущен (PID $!)" >> "$LOG"
elif [ ${#PIDS[@]} -gt 1 ]; then
    for ((i=1; i<${#PIDS[@]}; i++)); do
        kill -9 "${PIDS[$i]}" 2>/dev/null
    done
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WATCHDOG: Устранены дубликаты процессов" >> "$LOG"
fi

# Функция проверки локального TCP-порта
port_up() {
    python3 -c "import socket, sys; s=socket.socket(); s.settimeout(1); sys.exit(0 if s.connect_ex(('127.0.0.1', $1))==0 else 1)" 2>/dev/null
}

# 2. Контроль OpenAI Gateway (порт 9007)
if ! port_up 9007; then
    termux-wake-lock 2>/dev/null
    setsid python3 "$ROOT/scripts/openai_gateway.py" >> "$ROOT/logs/gateway_9007.log" 2>&1 < /dev/null &
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WATCHDOG: Поднят openai_gateway (9007)" >> "$LOG"
fi

# 3. Контроль Web Radio (порт 8088)
if ! port_up 8088; then
    termux-wake-lock 2>/dev/null
    setsid python3 "$ROOT/scripts/tubeteika_web_radio.py" >> "$ROOT/logs/radio_8088.log" 2>&1 < /dev/null &
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WATCHDOG: Поднято web_radio (8088)" >> "$LOG"
fi

# 4. Контроль WA Gateway (порт 3000)
if ! port_up 3000; then
    termux-wake-lock 2>/dev/null
    (cd "$ROOT/wa_gateway" && setsid npm start >> "$ROOT/logs/wa_3000.log" 2>&1 < /dev/null &)
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WATCHDOG: Поднят wa_gateway (3000)" >> "$LOG"
fi
