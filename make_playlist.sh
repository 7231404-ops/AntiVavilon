#!/bin/bash
echo "🔍 Индексация медиатеки Радио Тюбетейка..."
find ~/AntiVavilon/station_content/music/ -type f \( -name "*.mp3" -o -name "*.wav" \) | shuf > ~/AntiVavilon/playlist.m3u
TOTAL=$(wc -l < ~/AntiVavilon/playlist.m3u)
echo "✅ Плейлист сформирован! Всего треков в ротации: $TOTAL"
