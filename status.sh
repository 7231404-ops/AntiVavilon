#!/bin/bash
echo "=================================================="
echo "          A18 MESH v5.1 — SYSTEM STATUS           "
echo "=================================================="
echo "1. ДЕМОНЫ И ШЛЮЗЫ:"
pm2 status 2>/dev/null || pgrep -fl "node\|bash"
echo "--------------------------------------------------"
echo "2. ГОТОВНОСТЬ МЕДИА-СЕТКИ (7/7):"
ls -lh /sdcard/DCIM/*remix*CINEMA_FINAL.mp4 /sdcard/DCIM/*station_remix_cold_start.mp4 2>/dev/null
echo "=================================================="
