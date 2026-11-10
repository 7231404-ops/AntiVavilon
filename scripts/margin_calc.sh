#!/bin/bash
clear
echo "======================================================="
echo "        A18.SYSTEMS :: ФИНАНСОВЫЙ КАЛЬКУЛЯТОР         "
echo "======================================================="
echo ""
echo "--- ТЕКУЩИЙ СТАТУС B2B ВОРОНКИ ---"
if [ -f ~/AntiVavilon/data/leads.csv ]; then
    TOTAL_LEADS=$(wc -l < ~/AntiVavilon/data/leads.csv)
    POTENTIAL=$(awk -F',' '{sum+=$5} END {print sum}' ~/AntiVavilon/data/leads.csv)
    echo "Активных контактов в работе: $TOTAL_LEADS"
    echo "Суммарный потенциал воронки: $POTENTIAL KZT"
else
    echo "Файл leads.csv не найден"
fi
echo ""
echo "--- РАСЧЕТ ОДНОЙ B2B СДЕЛКИ (102 400 KZT) ---"
REVENUE=102400
SERVER_COST=12400
TAX=3072
NET_PROFIT=$((REVENUE - SERVER_COST - TAX))
echo "Выручка:                 102 400 KZT"
echo "Инфраструктура / Сервер:  12 400 KZT"
echo "Налог (3% СНР):            3 072 KZT"
echo "-------------------------------------------------------"
echo "ЧИСТАЯ МАРЖА С КЛИЕНТА:   $NET_PROFIT KZT (~85%)"
echo ""
echo "--- B2C ПАРТИИ (МАРЖИНАЛЬНОСТЬ ТОВАРОВ) ---"
printf "%-22s | %-8s | %-8s | %-8s\n" "Товар" "Закуп" "Продажа" "Маржа"
echo "-------------------------------------------------------"
printf "%-22s | %-8s | %-8s | %-8s\n" "Flame Diffuser" "3 200" "8 900" "5 700"
printf "%-22s | %-8s | %-8s | %-8s\n" "Smart Steam" "3 100" "8 900" "5 800"
printf "%-22s | %-8s | %-8s | %-8s\n" "A18-Pump" "4 800" "12 900" "8 100"
echo "======================================================="
read -p "Нажмите любую клавишу для продолжения..." -n 1 -r
