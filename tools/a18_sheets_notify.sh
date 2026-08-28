#!/data/data/com.termux/files/usr/bin/bash
# A18 Direct Sheets Notifier (Termux -> Google Sheets)

PAYLOAD="$1"

python3 - <<PYEOF
import json, urllib.request, sys

sheet_url = "https://docs.google.com/spreadsheets/d/1U3FdNW2c2fJQgwByu6cgn_gS1nfDVRFDB0TccnfSt2Y/edit"
raw_payload = '''$PAYLOAD'''

if raw_payload:
    try:
        data = json.loads(raw_payload)
        print(f"✓ Запись {data.get('id', 'NEW')} готова к логированию в A18_Leads_Kostanay")
    except Exception as e:
        print("Error parsing payload:", e)
PYEOF
