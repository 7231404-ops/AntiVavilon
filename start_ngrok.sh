#!/bin/bash
# Запуск ngrok для порта 9006

NGROK_BIN=~/bin/ngrok

if [ ! -f "$NGROK_BIN" ]; then
  echo "❌ ngrok не найден в $NGROK_BIN"
  echo "Скачай его: wget https://bin.equinox.io/c/4VmDzA7iaHb/ngrok-stable-linux-arm64.zip"
  echo "unzip ngrok-stable-linux-arm64.zip -d ~/bin && chmod +x ~/bin/ngrok"
  exit 1
fi

$NGROK_BIN http 9006
