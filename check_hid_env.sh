#!/bin/bash
echo "=== ДИАГНОСТИКА СРЕДЫ ВВОДА A18 ==="

# 1. Проверка ROOT
if command -v su >/dev/null 2>&1; then
    echo "[+] SU бинарник найден"
    su -c "id" 2>/dev/null && echo "[+] ROOT доступ: АКТИВЕН" || echo "[-] ROOT доступ: ТРЕБУЕТ ПОДТВЕРЖДЕНИЯ"
else
    echo "[-] SU бинарник отсутствует"
fi

# 2. Проверка uinput ядра Linux
if [ -e /dev/uinput ]; then
    echo "[+] /dev/uinput: ДОСТУПЕН"
else
    echo "[-] /dev/uinput: ОТСУТСТВУЕТ"
fi

# 3. Проверка физических USB Gadget HID дескрипторов
if [ -e /dev/hidg0 ]; then
    echo "[+] USB HID Gadget (/dev/hidg0): АКТИВЕН (Аппаратная клавиатура/мышь)"
else
    echo "[-] USB HID Gadget (/dev/hidg0): НЕ НАСТРОЕН"
fi

# 4. Проверка ADB
if command -v adb >/dev/null 2>&1; then
    echo "[+] ADB: УСТАНОВЛЕН"
    adb devices
else
    echo "[-] ADB: НЕ УСТАНОВЛЕН"
fi
echo "==================================="
