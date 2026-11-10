from pathlib import Path

rep_file = Path("/data/data/com.termux/files/home/AntiVavilon/scripts/daily_reporter.py")
code = rep_file.read_text(encoding="utf-8")

lead_calc = '''    # Подсчет B2B лидов
    b2b_count = 0
    leads_csv = BASE / "data" / "b2b_leads.csv"
    if leads_csv.exists():
        try:
            with open(leads_csv, "r", encoding="utf-8") as f:
                b2b_count = max(0, sum(1 for line in f if line.strip()) - 1)
        except Exception:
            pass
'''

if "b2b_leads" not in code:
    code = code.replace("    return {", lead_calc + "\n    return {")
    code = code.replace('"mem": mem_info', '"mem": mem_info,\n        "b2b_leads": b2b_count')
    
    target = 'f"  • Касса (Выручка): <b>{m[\'revenue\']}</b>\\n"'
    replacement = 'f"  • Касса (Выручка): <b>{m[\'revenue\']}</b>\\n"\\\n        f"  • B2B Лидов в базе: <b>{m.get(\'b2b_leads\', 0)}</b>\\n"'
    code = code.replace(target, replacement)
    
    rep_file.write_text(code, encoding="utf-8")
    print("[✓] daily_reporter.py дополнен счетчиком B2B-лидов.")
else:
    print("[*] Счетчик лидов уже встроен.")
