#!/usr/bin/env bash
clear
echo "======================================================="
echo "   A18 TELEMETRY :: МОНИТОР БОРТОВ (GPS + БИОМЕТРИЯ)   "
echo "======================================================="
echo ""
python3 ~/AntiVavilon/modules/telemetry_guard.py
echo ""
echo "--- ПОСЛЕДНИЕ СОБЫТИЯ СИНХРОНИЗАЦИИ БОРТОВ ---"
tail -n 5 ~/AntiVavilon/logs/telemetry.jsonl 2>/dev/null | python3 -c '
import sys, json

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        d = json.loads(line)
        truck = d.get("truck_id", "N/A")
        event = d.get("event", "N/A")
        ts = d.get("timestamp", "").replace("T", " ")[:19]
        geo = d.get("geofence", {})
        dist = geo.get("distance_to_target_m", "N/A")
        in_zone = "ДА" if geo.get("in_zone") else ("НЕТ" if geo.get("in_zone") is False else "-")
        bio = "ПОДТВЕРЖДЕНО" if d.get("biometrics", {}).get("fingerprint_verified") else "НЕТ"
        hash_code = d.get("biometrics", {}).get("proof_hash", "-")
        
        print(f"[{ts}] Борт: {truck} | Событие: {event}")
        print(f"       -> Геозона: {in_zone} (Дистанция: {dist} м) | Отпечаток: {bio} [Хэш: {hash_code}]")
    except Exception:
        continue
'
echo ""
echo "======================================================="
read -n 1 -s -r -p "Нажмите любую клавишу для возврата в меню..."
