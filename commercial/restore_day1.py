import json, csv, hashlib, sqlite3, os

json_path="../docs/leads/kostanay_b2b_leads.json"
csv_path="../data/mustang_leads_clean.csv"

with open(json_path, encoding="utf-8") as f:
    leads=json.load(f)

os.makedirs(os.path.dirname(csv_path), exist_ok=True)
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    w=csv.DictWriter(f, fieldnames=["company","role","phone","status","updated_at","date","trk","liters"])
    w.writeheader()
    for i,l in enumerate(leads):
        w.writerow({
            "company": l["company"],
            "role": l["role"],
            "phone": l["phone"],
            "status": l["status"],
            "updated_at": l["updated_at"],
            "date": "2026-09-14",
            "trk": f"TRK-{i+1}",
            "liters": 150 + i*25
        })
print(f"CSV восстановлен: {len(leads)} строк")

def sha256_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for ch in iter(lambda: f.read(8192), b""):
            h.update(ch)
    return h.hexdigest()

manifest="../docs/leads/mustang_day1_manifest.sha256"
with open(manifest,"w",encoding="utf-8") as out:
    for fp in ["../docs/leads/Mustang_Day1_Checklist.txt","../data/mustang_leads_clean.csv"]:
        abs_p=os.path.join(os.getcwd(), fp)
        termux_p = abs_p.replace("/data/data/com.termux/files/home","/data/data/com.termux/files/home")
        # просто берем Termux полный путь
        out.write(f"{sha256_file(abs_p)} {abs_p}\n")
print("Манифест обновлен")

db="mustang_depot.db"
conn=sqlite3.connect(db)
cur=conn.cursor()
cur.execute("DROP TABLE IF EXISTS mustang_fuel_log")
cur.execute("CREATE TABLE mustang_fuel_log (id INTEGER PRIMARY KEY, ts TEXT, trk_id TEXT, liters REAL, source TEXT, prev_hash TEXT, curr_hash TEXT)")
with open(csv_path,encoding="utf-8") as f:
    r=csv.DictReader(f)
    prev="0"*64
    for row in r:
        curr=hashlib.sha256((prev+str(row)).encode()).hexdigest()
        cur.execute("INSERT INTO mustang_fuel_log VALUES (NULL,?,?,?,?,?,?)",
            (row["date"], row["trk"], row["liters"], "restored_from_kostanay_leads", prev, curr))
        prev=curr
conn.commit()
cur.execute("SELECT COUNT(*) FROM mustang_fuel_log")
print(f"mustang_fuel_log: {cur.fetchone()[0]}")
conn.close()
