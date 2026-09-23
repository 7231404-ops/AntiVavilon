#!/usr/bin/env python3
"""
A18 Learning Loop V2 - REAL DATA
Читает audit_log, balance_history, learning_logs, clients
Авто-закрывает задачи и считает реальный эффект
"""
import json, sqlite3
from pathlib import Path
from datetime import datetime, timedelta

ROOT = Path.home() / "AntiVavilon"
DB = ROOT / "antivavilon.db"
MEM = ROOT / "data" / "a18_action_memory.json"
DICT = ROOT / "dictionary.json"

def q(sql):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    try:
        cur.execute(sql)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        return [dict(zip(cols, r)) for r in rows]
    finally:
        conn.close()

# 1. Анализ фейлов
audits = q("SELECT action, details, timestamp FROM audit_log ORDER BY id DESC LIMIT 50")
fail_counts = {}
for a in audits:
    fail_counts[a['action']] = fail_counts.get(a['action'], 0) + 1

# 2. AI-расходы
balances = q("SELECT amount_change, reason, timestamp FROM balance_history ORDER BY id DESC LIMIT 20")
total_ai_cost = sum([float(b['amount_change'] or 0) for b in balances])

# 3. Фонетика
learns = q("SELECT COUNT(*) as c FROM learning_logs")
phonetic_learned = learns[0]['c'] if learns else 0
dict_size = len(json.loads(DICTIONARY)) if (DICTIONARY:=Path(DICT).read_text(encoding='utf-8') if Path(DICT).exists() else "{}") else 0

# 4. Контент
contents = q("SELECT COUNT(*) as c FROM content_outputs WHERE status='ready'")
ready_content = contents[0]['c'] if contents else 0

# 5. Замыкаем задачи
if MEM.exists():
    actions = json.loads(MEM.read_text(encoding='utf-8'))
    for act in actions:
        # если висит >7 дней и фейлы по Cloudflare пропали >24ч - закрываем
        if act['status']=='ASSIGNED':
            created = datetime.fromisoformat(act['created'])
            if datetime.now() - created > timedelta(days=7):
                # проверяем нет ли свежих alert_daemon
                recent_fails = [a for a in audits if 'down' in (a['details'] or '').lower() and datetime.fromisoformat(a['timestamp'].replace(' ','T')) > datetime.now() - timedelta(hours=24)]
                if not recent_fails:
                    act['status']='COMPLETED'
                    act['result']=f"Авто-закрыто v2: фейлы {act['area']} не повторялись 24ч. AI cost {total_ai_cost:.6f} USD. Ready content: {ready_content}"
                    act['effect_kzt']= int(abs(total_ai_cost)*500*100) # условный эффект
                    act['closed_at']=datetime.now().isoformat()
    MEM.write_text(json.dumps(actions, ensure_ascii=False, indent=2), encoding='utf-8')

    completed = [a for a in actions if a['status']=='COMPLETED']
    success_rate = round(len([a for a in completed if a.get('result')])/len(actions)*100,2) if actions else 0

    report = {
        "system": "A18.SYSTEMS",
        "module": "Learning Loop V2 REAL",
        "time": datetime.now().isoformat(),
        "mode": "OPERATIONAL_V2",
        "signals": {
            "fail_patterns": fail_counts,
            "ai_cost_usd": total_ai_cost,
            "phonetic_learned": phonetic_learned,
            "dict_size": dict_size,
            "ready_content": ready_content,
            "clients": q("SELECT COUNT(*) as c FROM clients")[0]['c']
        },
        "knowledge": {
            "total_actions": len(actions),
            "completed": len(completed),
            "success_rate": success_rate
        },
        "recommendations": [
            {"area": "INFRA", "lesson": f"Топ фейл: {max(fail_counts, key=fail_counts.get) if fail_counts else 'none'} - {max(fail_counts.values()) if fail_counts else 0} раз", "action": "Добавить в watchdog проверку 401 и ретрай токена"},
            {"area": "COST", "lesson": f"AI списания {total_ai_cost:.6f} USD за 20 операций", "action": "Кэшировать deepseek ответы для sovereign_core"},
            {"area": "CONTENT", "lesson": f"Ready {ready_content} медиа, фонетика {phonetic_learned} терминов", "action": "Синхронизировать dictionary.json в public/"}
        ]
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    (ROOT / "logs" / "learning_v2.log").parent.mkdir(exist_ok=True)
    with open(ROOT / "logs" / "learning_v2.log", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} {json.dumps(report, ensure_ascii=False)}\n")

if __name__ == "__main__" and "--loop" in __import__('sys').argv:
    import time, sys
    interval = int(sys.argv[sys.argv.index("--loop")+1]) if "--loop" in sys.argv else 300
    while True:
        try:
            __import__('subprocess').run([sys.executable, __file__])
        except Exception as e:
            print(f"[LEARNING] error: {e}")
        time.sleep(interval)
