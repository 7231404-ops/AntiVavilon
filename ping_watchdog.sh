#!/bin/bash
ping -c 1 8.8.8.8 > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "⚠️ Связь потеряна! Перезапуск сетевых служб..."
    termux-telephony-deviceinfo > /dev/null 2>&1
fi
