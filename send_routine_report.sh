#!/data/data/com.termux/files/usr/bin/bash
export PATH="/data/data/com.termux/files/usr/bin:$PATH"
DIR="$HOME/AntiVavilon"
SVC_DIR="/data/data/com.termux/files/usr/var/service"
LOG_RUNNER="$DIR/quant_clob/data/runner.log"

# Подгрузка токена и ID администратора из .control_channel.env / .env
BOT_TOKEN=$(grep -E "^TELEGRAM_BOT_TOKEN=" "$DIR/.control_channel.env" "$DIR/.env" 2>/dev/null | head -n 1 | cut -d'=' -f2- | tr -d '"' | tr -d "'")
CHAT_ID=$(grep -E "^(ALLOWED_CHAT_ID|ADMIN_CHAT_ID|TELEGRAM_CHAT_ID)=" "$DIR/.control_channel.env" "$DIR/.env" 2>/dev/null | head -n 1 | cut -d'=' -f2- | tr -d '"' | tr -d "'")
[ -z "$CHAT_ID" ] && CHAT_ID="1853566764"

# 1. Системные метрики узла
SVC_FAIL=$(sv status $SVC_DIR/* 2>/dev/null | grep -E "^(fail|down):" | wc -l | tr -d ' ')
SVC_TOTAL=$(ls -d $SVC_DIR/*/ 2>/dev/null | wc -l | tr -d ' ')
STATUS_RADIO=$(curl -s --max-time 2 http://127.0.0.1:8088/stats >/dev/null && echo "UP" || echo "DOWN")
STATUS_GW=$(curl -s --max-time 2 http://127.0.0.1:9007/health >/dev/null && echo "UP" || echo "DOWN")
MEM_FREE=$(free -m 2>/dev/null | awk '/Mem:/ {print $7 " MB"}' || echo "N/A")
LA=$(uptime 2>/dev/null | awk -F'load average:' '{print $2}' | sed 's/^[ \t]*//' || echo "N/A")

# 2. Квантовая телеметрия A18 Node
TICKS=$(wc -l < "$LOG_RUNNER" 2>/dev/null | tr -d ' ' || echo "0")
LAST_LINE=$(tail -n 1 "$LOG_RUNNER" 2>/dev/null || echo "")
BTC_PRICE=$(echo "$LAST_LINE" | grep -o 'BTC: \$[0-9.]*' | cut -d'$' -f2 || echo "")
[ -z "$BTC_PRICE" ] && BTC_PRICE="N/A"
SORTINO_INFO=$(python3 "$DIR/quant_clob/sortino_optimizer.py" 2>/dev/null || echo "N/A")

# 3. Телеметрия локальной CRM и ОФД (SQLite)
CRM_INFO=$(python3 -c 'import sqlite3, os
db=os.path.expanduser("~/AntiVavilon/data/leads_crm.db")
if not os.path.exists(db):
    print("БД leads_crm.db не найдена")
else:
    c=sqlite3.connect(db)
    t=c.execute("SELECT COUNT(*) FROM b2b_leads").fetchone()[0]
    w=c.execute("SELECT COUNT(*) FROM b2b_leads WHERE status=\"WON\"").fetchone()[0]
    pipe=c.execute("SELECT COALESCE(SUM(deal_amount_kzt),0) FROM b2b_leads WHERE status!=\"WON\"").fetchone()[0]
    cash=c.execute("SELECT COALESCE(SUM(deal_amount_kzt),0) FROM b2b_leads WHERE status=\"WON\"").fetchone()[0]
    print(f"Лидов: {t} (WON: {w}) | Воронка: {pipe} KZT | Касса: {cash} KZT")' 2>/dev/null || echo "Ошибка чтения CRM")

OFD_INFO=$(python3 -c 'import sqlite3, os
db=os.path.expanduser("~/AntiVavilon/ofd_queue.db")
if not os.path.exists(db):
    print("БД ofd_queue.db не найдена")
else:
    c=sqlite3.connect(db)
    s=c.execute("SELECT COUNT(*) FROM receipts WHERE status=\"SYNCED\"").fetchone()[0]
    q=c.execute("SELECT COUNT(*) FROM receipts WHERE status=\"QUEUED\"").fetchone()[0]
    print(f"SYNCED: {s} | QUEUED: {q}")' 2>/dev/null || echo "Ошибка чтения ОФД")

MSG="📊 *Сводка Citadel A18 ($(date +%H:%M))*
• Узел: runit \`$((SVC_TOTAL - SVC_FAIL))/$SVC_TOTAL\` (fail: \`$SVC_FAIL\`) | RAM free: \`$MEM_FREE\` | LA: \`$LA\`
• Шлюзы: LLM 9007 \`$STATUS_GW\` | Radio 8088 \`$STATUS_RADIO\`
• ОФД: \`$OFD_INFO\`
• Квантовый контур: тики \`$TICKS\` | BTC \`\$$BTC_PRICE\` | Sortino: $SORTINO_INFO
• CRM: $CRM_INFO"

RESP=$(curl -s --connect-timeout 10 --max-time 20 --retry 3 --retry-delay 2 -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" \
  -d chat_id="$CHAT_ID" \
  -d parse_mode="Markdown" \
  --data-urlencode text="$MSG")

echo "[$(date '+%Y-%m-%d %H:%M:%S')] TG_RESP=$(echo "$RESP" | grep -o '"ok":true' || echo "$RESP")"
