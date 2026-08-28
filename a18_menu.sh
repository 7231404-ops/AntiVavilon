#!/bin/bash
cd ~/AntiVavilon

while true; do
    clear
    echo "======================================================="
    echo "🎙 A18 SYSTEMS — ИНТЕРАКТИВНЫЙ ПУЛЬТ ОПЕРАТОРА"
    echo "======================================================="
    echo " 1. 🚀 Экспресс-проверка системы (Flight Check)"
    echo " 2. 📊 Статус системы и температура железа"
    echo " 3. 📻 Сгенерировать свежую пачку эфира (Шоу, Реклама)"
    echo " 4. 🏛️ Запустить показ Демо-Стенда для КТЖ"
    echo " 5. 🎁 Создать музыкальный видео-подарок (MP4)"
    echo " 6. 💾 Создать резервный бэкап в Downloads"
    echo " 7. 📑 Сформировать и вывести Telegram-отчёт"
    echo " 8. 📤 Собрать и отправить ZIP-пакет в Telegram"
    echo " 9. 📜 Просмотреть последние логи"
    echo " 0. 🚪 Выход"
    echo "======================================================="
    read -p "Выберите действие [0-9]: " choice

    case $choice in
        1) python3 a18_flight_check.py; read -p "Нажмите Enter...";;
        2) ./a18_control.sh status; read -p "Нажмите Enter...";;
        3) python3 a18_infinite_radio_engine.py; read -p "Нажмите Enter...";;
        4) python3 a18_ktz_demo_showcase.py; read -p "Нажмите Enter...";;
        5) read -p "Имя: " name; read -p "Повод: " occ; python3 -c "import asyncio; from a18_video_gift import create_musical_video_gift; asyncio.run(create_musical_video_gift('$name', '$occ'))"; read -p "Нажмите Enter...";;
        6) ./a18_control.sh backup; read -p "Нажмите Enter...";;
        7) ./a18_control.sh report; read -p "Нажмите Enter...";;
        8) python3 a18_export_client_zip.py; python3 a18_send_pack_to_tg.py; read -p "Нажмите Enter...";;
        9) ./a18_control.sh logs; read -p "Нажмите Enter...";;
        0) exit 0;;
        *) sleep 1;;
    esac
done
