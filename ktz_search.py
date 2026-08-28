import sqlite3, sys

query = sys.argv[1] if len(sys.argv) > 1 else ""

conn = sqlite3.connect("mustang_depot.db")
cur = conn.cursor()

if query:
    cur.execute("SELECT code, topic, content FROM ktz_rules WHERE code LIKE ? OR topic LIKE ? OR content LIKE ?", 
                (f'%{query}%', f'%{query}%', f'%{query}%'))
else:
    cur.execute("SELECT code, topic, content FROM ktz_rules")

rows = cur.fetchall()
print("="*60)
print(f"📖 БАЗА ЗНАНИЙ ПТЭ/ОТ КТЖ (Найдено записей: {len(rows)})")
print("="*60)

for code, topic, content in rows:
    print(f"📌 [{code}] {topic}")
    print(f"   └─ {content}")
    print("-" * 60)

conn.close()
