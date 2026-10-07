import os
import json
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILES_FILE = os.path.join(BASE_DIR, "loco_profiles.json")
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")

def learn():
    if not os.path.exists(REPORT_FILE):
        return
    with open(REPORT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    profiles = {}
    for fact in data.get("facts", []):
        d = fact.get("details", {})
        loco = "UNKNOWN"
        dur = 0.0

        if isinstance(d, dict):
            loco = d.get("locomotive_id", "UNKNOWN")
            dur = float(d.get("duration_minutes", 0))
        elif isinstance(d, str):
            # Извлечение данных из текстового описания ранних фактов
            match_loco = re.search(r"(Т[ЭЕ]М\d*[-_]?\d+|2ТЭ10[МУ]?[-_]?\d+)", d, re.IGNORECASE)
            if match_loco:
                loco = match_loco.group(1).upper()
            match_dur = re.search(r"(\d+(?:\.\d+)?)\s*(?:мин|min)", d, re.IGNORECASE)
            if match_dur:
                dur = float(match_dur.group(1))

        if dur > 0:
            if loco not in profiles:
                profiles[loco] = {"events": 0, "durations": [], "norm_min": 90.0}
            profiles[loco]["events"] += 1
            profiles[loco]["durations"].append(dur)
            avg = sum(profiles[loco]["durations"]) / len(profiles[loco]["durations"])
            profiles[loco]["avg_duration"] = round(avg, 1)
            profiles[loco]["adaptive_limit"] = 85.0 if avg > 100.0 else 90.0
            profiles[loco]["risk"] = "HIGH" if avg > 100.0 else "NORMAL"

    with open(PROFILES_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2, ensure_ascii=False)
    print(f"[+] Profiles trained: {len(profiles)} units.")

if __name__ == "__main__":
    learn()
