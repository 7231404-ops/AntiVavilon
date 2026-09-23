#!/data/data/com.termux/files/usr/bin/bash
DISPATCHER="$HOME/AntiVavilon/modules/daily_dispatcher.py"
cp "$DISPATCHER" "$DISPATCHER.bak"
echo "[+] Бэкап сохранен: $DISPATCHER.bak"

python3 -c '
with open("'$DISPATCHER'", "r", encoding="utf-8") as f:
    code = f.read()

# 1. Импорт
if "from telemetry_guard import TelemetryGuard" not in code:
    code = code.replace("from schema_guard import SchemaGuard", "from schema_guard import SchemaGuard\nfrom telemetry_guard import TelemetryGuard")

# 2. Вызов инспекции
target_call = "daily_stats = engine.get_daily_stats()"
injection_call = """daily_stats = engine.get_daily_stats()
    t_audit = TelemetryGuard().inspect_and_audit()
    t_text = f"Событий зафиксировано: {t_audit[\"total_events\"]} | Статус: {t_audit[\"status\"]}\\nРаспределение: {t_audit.get(\"events\", {})}"
"""
if "TelemetryGuard().inspect_and_audit()" not in code:
    code = code.replace(target_call, injection_call)

# 3. Вставка 9-го блока в шаблон отчёта
target_report = "f\"8. МОНИТОРИНГ ДЕМОНОВ (Live-Check):\\n{live_res[\x27report_text\x27]}\\n\\n\""
injection_report = "f\"8. МОНИТОРИНГ ДЕМОНОВ (Live-Check):\\n{live_res[\x27report_text\x27]}\\n\\n\" \\\n        f\"9. ТЕЛЕМЕТРИЯ И РАДИО-102 (TelemetryGuard):\\n{t_text}\\n\\n\""

if "9. ТЕЛЕМЕТРИЯ И РАДИО-102" not in code:
    code = code.replace(target_report, injection_report)

with open("'$DISPATCHER'", "w", encoding="utf-8") as f:
    f.write(code)
print("[OK] TelemetryGuard успешно интегрирован 9-м сектором в daily_dispatcher.py")
'
