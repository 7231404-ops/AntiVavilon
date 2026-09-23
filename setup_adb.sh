#!/bin/bash
echo "=== АКТИВАЦИЯ ИИ-МОСТА (ADB WIRELESS) ==="
echo ""
echo "1. Откройте: Настройки -> Для разработчиков -> Беспроводная отладка"
echo "2. Нажмите: 'Подключить с помощью кода сопряжения'"
echo ""

read -p "Введите ПОРТ сопряжения (5 цифр после двоеточия): " PAIR_PORT
read -p "Введите КОД сопряжения (6 цифр): " PAIR_CODE

echo ""
echo "⏳ Выполняем сопряжение..."
adb pair 127.0.0.1:$PAIR_PORT $PAIR_CODE

echo ""
echo "3. Закройте окно с кодом и посмотрите ОСНОВНОЙ ПОРТ на экране 'Беспроводная отладка'"
read -p "Введите ОСНОВНОЙ ПОРТ: " MAIN_PORT

echo ""
echo "⏳ Подключаем управление..."
adb connect 127.0.0.1:$MAIN_PORT

echo ""
echo "🔍 Проверка физического моста..."
SIZE=$(adb shell wm size 2>/dev/null)

if [[ $SIZE == *"Physical size"* ]]; then
    echo "🟢 УСПЕХ! Физический мост активен."
    echo "Разрешение экрана: $SIZE"
    echo "$MAIN_PORT" > ~/AntiVavilon/.adb_port
else
    echo "❌ Ошибка авторизации. Проверьте порты и повторите."
fi
