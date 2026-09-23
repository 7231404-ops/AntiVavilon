import sqlite3, statistics, json
from collections import defaultdict

conn=sqlite3.connect('commercial/mustang_depot.db')
cur=conn.cursor()
cur.execute("SELECT trk_id, liters FROM mustang_fuel_log")
data=defaultdict(list)
for trk, lit in cur.fetchall():
    data[trk].append(lit)

model={}
for trk, vals in data.items():
    mean = statistics.mean(vals)
    stdev = statistics.stdev(vals) if len(vals)>1 else 0
    model[trk] = {"mean": mean, "stdev": stdev, "count": len(vals)}
    print(f"{trk}: норма {mean}±{stdev} л (n={len(vals)})")

with open("commercial/model_a18.json","w",encoding="utf-8") as f:
    json.dump(model,f,ensure_ascii=False,indent=2)
print("✅ model_a18.json сохранен")
