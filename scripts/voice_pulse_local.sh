#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
RAW=$(python3 "${BASE_DIR}/scripts/sheriff_pulse.py")

KAZNA=$(echo "$RAW" | grep "Kazna (Settled)" | sed -E 's/.*: *([0-9,\.]+).*/\1/' | cut -d'.' -f1 | tr -d ',')
PAID=$(echo "$RAW" | grep "Paid Orders" | sed -E 's/.*: *([0-9]+).*/\1/')
BAT=$(echo "$RAW" | grep "Power/Battery" | sed -E 's/.*: *([0-9]+)%.*/\1/')

PHRASE="Статус узла. Казна ${KAZNA} тенге. Оплачено заказов: ${PAID}. Заряд батареи: ${BAT} процентов."
termux-tts-speak -l ru -r 1.0 "$PHRASE"
