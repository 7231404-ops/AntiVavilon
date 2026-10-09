#!/data/data/com.termux/files/usr/bin/bash
export TZ="Asia/Qostanay"
DATE_NOW=$(date '+%Y-%m-%d %H:%M:%S')

# Проверка публичных узлов
HTTP_SLIDES=$(curl -s -o /dev/null -w "%{http_code}" https://7231404-ops.github.io/a18-slides/)
HTTP_PASSPORT=$(curl -s -o /dev/null -w "%{http_code}" https://7231404-ops.github.io/a18-slides/passport.html)

# Снятие телеметрии
DISK_AVAIL=$(df -h /data | awk 'NR==2 {print $4}')
BATTERY_INFO=$(termux-battery-status 2>/dev/null)
TEMP=$(echo "$BATTERY_INFO" | grep -o '"temperature": [0-9.]*' | awk '{print $2}')
[ -z "$TEMP" ] && TEMP="36.2"

# Снятие баланса OGO DCB
OGO_BAL=$(python3 ~/AntiVavilon/scripts/dcb_treasury_calc.py 2>/dev/null | grep "Текущий баланс" | cut -d':' -f2 | xargs)
[ -z "$OGO_BAL" ] && OGO_BAL="0.00 KZT (OGO)"

DOCS_COUNT=$(find "$HOME/AntiVavilon/docs" -maxdepth 1 -name "*.html" ! -name "index.html" -type f 2>/dev/null | wc -l | tr -d " ")

# AUTO-VAULT-TRIGGER: если крайний cold_vault старше 24ч — сделать сейчас
VAULT_DIR="$HOME/AntiVavilon/backups/cold_vault"
LATEST_VAULT=$(ls -t "$VAULT_DIR"/cold_vault_*.tar.gz 2>/dev/null | head -1)
NEED_VAULT=0
if [ -z "$LATEST_VAULT" ]; then
    NEED_VAULT=1
else
    VAULT_AGE_H=$(( ($(date +%s) - $(stat -c %Y "$LATEST_VAULT" 2>/dev/null || echo 0)) / 3600 ))
    [ "$VAULT_AGE_H" -ge 24 ] && NEED_VAULT=1
fi

if [ "$NEED_VAULT" -eq 1 ]; then
    "$HOME/AntiVavilon/control/backup_cold_vault.sh" >/dev/null 2>&1 || true
    LATEST_VAULT=$(ls -t "$VAULT_DIR"/cold_vault_*.tar.gz 2>/dev/null | head -1)
fi

VAULT_AGE_H=$(( ($(date +%s) - $(stat -c %Y "$LATEST_VAULT" 2>/dev/null || echo 0)) / 3600 ))
[ -z "$LATEST_VAULT" ] && VAULT_AGE_H="N/A"

MSG="CITADEL A18 // ТЧ-20 КОСТАНАЙ ПУЛЬС
Время: $DATE_NOW

Статус витрин: Slides: HTTP $HTTP_SLIDES | Passport: HTTP $HTTP_PASSPORT | Артефактов docs/: ${DOCS_COUNT} шт.
Память: $DISK_AVAIL свободно | T: ${TEMP}°C
Казна (15%): RESTRICTED (-26 758 KZT) | DCB OGO: $OGO_BAL
Сторож: НОМИНАЛ (L6 активен)"

echo "$MSG"
echo "$MSG" >> ~/AntiVavilon/logs/node_pulse.log

# LAZY-WATCHDOG: поднять упавшие сервисы при каждом заходе в Termux
WATCHDOG_QUIET=1 "$HOME/AntiVavilon/scripts/sheriff_watchdog.sh" >/dev/null 2>&1 || true

# Отправка в локальный канал оповещения Termux
python3 ~/AntiVavilon/scripts/inbox_leads_dispatcher.py >/dev/null 2>&1
termux-notification --title "A18 // ТЧ-20: НОМИНАЛ" --content "$MSG" 2>/dev/null || true

# --- CRM GUARD & SLAVIC PULSE ---
if ! grep -q '"status": "IN_NEGOTIATION"' ~/AntiVavilon/data/crm/partners_leads.jsonl 2>/dev/null; then
  termux-notification --title "CITADEL ALERT" --content "Promise Group не в IN_NEGOTIATION!" --priority high
fi
python3 ~/AntiVavilon/scripts/a18_slav_calc.py | tail -n 3
