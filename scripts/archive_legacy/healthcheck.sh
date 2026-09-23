#!/usr/bin/env bash
# AntiVavilon Node Healthcheck v1.0
# Один запуск — полный срез: cron, БД, цепь, процессы, финансы, Telegram.
set -uo pipefail

H="$HOME/AntiVavilon"
ENV_FILE="$H/.control_channel.env"
ADMIN_FILE="$H/admin_chat.id"
FAIL=0

green() { printf "\033[32m%s\033[0m\n" "$1"; }
red()   { printf "\033[31m%s\033[0m\n" "$1"; FAIL=$((FAIL+1)); }
gray()  { printf "\033[90m%s\033[0m\n" "$1"; }

echo "════════════════════════════════════════════════════════════"
echo "  ANTIVAVILON HEALTHCHECK — $(date '+%Y-%m-%d %H:%M:%S %Z')"
echo "════════════════════════════════════════════════════════════"

# ── 1. Cron ─────────────────────────────────────────────────
echo "[1] CRON"
n=$(crontab -l 2>/dev/null | grep -c "AntiVavilon")
if [ "$n" -ge 15 ]; then green "  ✅ $n задач в crontab"; else red "  ❌ cron: только $n задач"; fi
for s in watchdog.sh alert_watchdog.sh watchdog_chain.sh rotate_evidence.py \
         gate_self_test.py backup_cluster.sh send_daily_report.sh; do
    c=$(crontab -l 2>/dev/null | grep -c "$s")
    [ "$c" -eq 0 ] && red "  ❌ $s отсутствует в cron" || gray "     • $s: $c"
done

# ── 2. Процессы ─────────────────────────────────────────────
echo "[2] ПРОЦЕССЫ"
for p in "remote_bot.py" "http_api.py"; do
    if pgrep -f "$p" >/dev/null; then
        green "  ✅ $p (PID $(pgrep -f "$p" | head -1))"
    else
        red "  ❌ $p не запущен"
    fi
done

# ── 3. Базы и финансы ──────────────────────────────────────
echo "[3] ФИНАНСЫ"
for db in antivavilon a18_ledger; do
    if [ ! -f "$H/$db.db" ]; then red "  ❌ $db.db отсутствует"; continue; fi
    ic=$(sqlite3 "$H/$db.db" "PRAGMA integrity_check;" 2>/dev/null | head -1)
    [ "$ic" = "ok" ] && gray "     • $db: integrity ok" || red "  ❌ $db integrity: $ic"
    line=$(sqlite3 "$H/$db.db" \
      "SELECT count(*)||' / '||coalesce(sum(amount),0)||' KZT' FROM orders WHERE status='PAID';" 2>/dev/null)
    echo "     • $db: $line"
done
A=$(sqlite3 "$H/antivavilon.db" "SELECT count(*)||'/'||coalesce(sum(amount),0) FROM orders WHERE status='PAID';" 2>/dev/null)
B=$(sqlite3 "$H/a18_ledger.db"  "SELECT count(*)||'/'||coalesce(sum(amount),0) FROM orders WHERE status='PAID';" 2>/dev/null)
[ "$A" = "$B" ] && green "  ✅ Баланс синхронизирован: $A" || red "  ❌ Рассинхрон: antivavilon=$A, ledger=$B"

# ── 4. Hash-chain ──────────────────────────────────────────
echo "[4] HASH-CHAIN"
if out=$(python3 "$H/scripts/verify_chain.py" 2>&1); then
    echo "$out" | grep -q "✅" && green "  ✅ $(echo "$out" | tail -1)" || red "  ❌ $out"
else
    red "  ❌ verify_chain: $out"
fi

# ── 5. Telegram ────────────────────────────────────────────
echo "[5] TELEGRAM"
if [ -f "$ENV_FILE" ] && [ -f "$ADMIN_FILE" ]; then
    TOKEN=$(grep -oP 'TELEGRAM_BOT_TOKEN="\K[^"]+' "$ENV_FILE" | tail -1)
    GET=$(curl -s --max-time 8 "https://api.telegram.org/bot${TOKEN}/getMe" | head -c 200)
    echo "$GET" | grep -q '"ok":true' && green "  ✅ Bot API: ok" || red "  ❌ Bot API: $(echo "$GET" | head -c 80)"
else
    red "  ❌ env или admin_chat.id отсутствует"
fi

# ── 6. Свежесть бэкапа ─────────────────────────────────────
echo "[6] БЭКАПЫ"
LAST=$(ls -t "$H/backups/antivavilon_cluster_"*.tar.gz 2>/dev/null | head -1)
if [ -n "$LAST" ]; then
    age=$(( ($(date +%s) - $(stat -c %Y "$LAST" 2>/dev/null || stat -f %m "$LAST")) / 3600 ))
    if [ "$age" -lt 48 ]; then green "  ✅ $(basename "$LAST") ($age ч назад)"
    else red "  ⚠️ $(basename "$LAST") — $age ч назад (>48ч)"; fi
else
    red "  ❌ Кластерных архивов нет"
fi

# ── Итог ───────────────────────────────────────────────────
echo "════════════════════════════════════════════════════════════"
if [ "$FAIL" -eq 0 ]; then green "✅ NODE HEALTHY — все контуры в норме"
else red "❌ ПРОБЛЕМ: $FAIL — см. выше"; fi
exit "$FAIL"
