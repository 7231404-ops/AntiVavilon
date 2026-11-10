#!/bin/bash
set -e

# 1. Получаем текущую температуру и погоду по Костанаю
WEATHER=$(curl -s "wttr.in/Kostanay?format=%t,+%C" | tr -d '+')

DATE_STR=$(date +"%d.%m.%Y")

TEXT="Говорит узел Цитадель А18, город Костанай. Сводка на ${DATE_STR}. Текущая температура в городе: ${WEATHER}. Магистрали и теплосети функционируют в штатном режиме. Цифровые сервисы узла работают без сбоев."

echo "[*] Текст сводки: $TEXT"
~/AntiVavilon/make_broadcast_shorts.sh "$TEXT"
