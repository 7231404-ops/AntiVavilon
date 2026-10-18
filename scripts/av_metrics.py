#!/usr/bin/env python3
import sys
import json
import subprocess
from pathlib import Path

BASE_DIR = Path('/data/data/com.termux/files/home/AntiVavilon')
MEM_DIR = BASE_DIR / 'memory_of_kostanay'
STORIES_DIR = MEM_DIR / 'db' / 'stories'
LORE_DIR = MEM_DIR / 'lore'
B_LEDGER = MEM_DIR / 'db' / 'broadcast_ledger.jsonl'
Q_LEDGER = MEM_DIR / 'db' / 'queue_ledger.jsonl'

debug_mode = "--debug" in sys.argv

# 1. Аптайм демона
res_sv = subprocess.run(["sv", "status", "tubeteika-8088"], capture_output=True, text=True)
uptime_str = "0s"
if res_sv.returncode == 0 and "(" in res_sv.stdout:
    try:
        uptime_str = res_sv.stdout.split("(")[1].split(")")[1].strip()
    except Exception:
        uptime_str = res_sv.stdout.strip()

# 2. Чтение плана (Intent)
intent_map = {}
if Q_LEDGER.exists() and Q_LEDGER.stat().st_size > 0:
    with open(Q_LEDGER, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                q = json.loads(line.strip())
                s_id = q.get('story_id') or q.get('id')
                h = q.get('master_sha256') or q.get('sha256') or q.get('hash')
                if s_id and h:
                    intent_map[s_id] = h
            except Exception:
                pass

# 3. Трёхзвенный аудит фактов эфира (Execution)
broadcast_events = []
strict_pass = 0
legacy_pass = 0
audit_fail = 0

if debug_mode:
    print("=== ПОСТРОЧНЫЙ АУДИТ ЖУРНАЛА ЭФИРА (EXECUTION) ===")

if B_LEDGER.exists() and B_LEDGER.stat().st_size > 0:
    with open(B_LEDGER, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                ev = json.loads(line.strip())
                broadcast_events.append(ev)
                
                s_id = ev.get('story_id') or ev.get('id')
                h_fact = ev.get('master_sha256') or ev.get('sha256') or ev.get('hash')
                t_fact = ev.get('timestamp', 'N/A')
                h_plan = intent_map.get(s_id)
                
                # Градация: STRICT PASS / PASS / FAIL
                if h_plan and h_fact and h_plan == h_fact:
                    status_lbl = "STRICT PASS"
                    strict_pass += 1
                    reason = "EXACT MATCH (Intent SHA == Execution SHA)"
                elif h_plan and h_fact and h_plan != h_fact:
                    status_lbl = "FAIL"
                    audit_fail += 1
                    reason = f"COLLISION/MISMATCH (Plan: {h_plan[:10]} != Fact: {h_fact[:10]})"
                elif h_fact and len(h_fact) == 64 and all(c in '0123456789abcdefABCDEF' for c in h_fact):
                    status_lbl = "PASS"
                    legacy_pass += 1
                    reason = "VALID FACT HASH (Legacy / No Intent Record)"
                else:
                    status_lbl = "FAIL"
                    audit_fail += 1
                    reason = "INVALID / CORRUPTED HASH"

                if debug_mode:
                    print(f"[{status_lbl:<11}] #{idx} ID: {s_id} | Время: {t_fact}")
                    print(f"             План: {h_plan}")
                    print(f"             Факт: {h_fact}")
                    print(f"             Вердикт: {reason}\n")

            except Exception as e:
                audit_fail += 1
                if debug_mode:
                    print(f"[FAIL       ] #{idx} Ошибка чтения записи: {e}")

total_broadcasts = len(broadcast_events)

# 4. Анализ базы и хронометража
total_stories = len(list(STORIES_DIR.glob("*.json"))) if STORIES_DIR.exists() else 0
chars_count = len(list(LORE_DIR.glob("*.json"))) if LORE_DIR.exists() else 0

durations = []
if STORIES_DIR.exists():
    for sf in STORIES_DIR.glob("*.json"):
        try:
            sd = json.load(open(sf, encoding='utf-8'))
            dur = sd.get('audio', {}).get('duration_sec', 0.0)
            if dur > 0:
                durations.append(dur)
        except Exception:
            pass

avg_duration = round(sum(durations) / len(durations), 1) if durations else 0.0
total_air_time_sec = round(sum(durations), 1)

total_valid = strict_pass + legacy_pass
integrity_rate = f"{(total_valid / total_broadcasts * 100):.1f}%" if total_broadcasts > 0 else "N/A"
strict_rate = f"{(strict_pass / total_broadcasts * 100):.1f}%" if total_broadcasts > 0 else "N/A"

print("==================================================================")
print("             АНТИВАВИЛОН // ТЕЛЕМЕТРИЯ И НАБЛЮДАЕМОСТЬ             ")
print("==================================================================")
print(f"Аптайм демона (runit)     : {uptime_str}")
print(f"Эфиров зафиксировано      : {total_broadcasts}")
print("------------------------------------------------------------------")
print(f"  [+] STRICT PASS (Сквозной): {strict_pass}")
print(f"  [*] PASS (Легаси-валидно) : {legacy_pass}")
print(f"  [-] FAIL (Провалено)      : {audit_fail}")
print("------------------------------------------------------------------")
print(f"Общая целостность архива  : {integrity_rate}")
print(f"Строгое сквозное покрытие : {strict_rate}")
print("------------------------------------------------------------------")
print(f"Уникальных архетипов      : {chars_count}")
print(f"Сюжетов в золотом фонде   : {total_stories}")
print(f"Средний хронометраж       : {avg_duration} с")
print(f"Суммарный хронометраж lore: {total_air_time_sec} с")
print("==================================================================")
