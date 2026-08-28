#!/bin/bash
cd ~/AntiVavilon
# Здесь должна быть генерация нового выпуска (пока заглушка)
# Например, копирование тестового файла
# cp /путь/к/новому/выпуску.mp3 public/current_episode.mp3

# Деплой на Surge
surge ./public a18-radio.surge.sh
echo "✅ Выпуск опубликован!"
