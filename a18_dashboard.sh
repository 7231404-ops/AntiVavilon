#!/bin/bash
clear
echo "================================================================="
echo "        🏛️ A18 / A22 SOVEREIGN ORACLE — COMMAND CENTER"
echo "================================================================="
echo " 1) 🖥️  Проверить Телеметрию и Статус (health)"
echo " 2) 🧪  Протестировать Odoo ERP Bridge"
echo " 3) ⚖️  Запустить Весовой Аудит A22 (Тестовый замер)"
echo " 4) 📑  Посмотреть Журнал Аудита SHA-256"
echo " 0) 🚪  Выход"
echo "================================================================="
read -p "Выберите действие [0-4]: " choice

case $choice in
    1) ./a18 health ;;
    2) ./a18 test-odoo ;;
    3) python3 a22_isp_relay.py ;;
    4) cat docs/audit/sha256_audit.log ;;
    0) echo "Выход..."; exit 0 ;;
    *) echo "Неверный выбор." ;;
esac
