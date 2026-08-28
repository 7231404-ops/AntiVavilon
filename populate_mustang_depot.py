import sqlite3
import datetime

DB_PATH = 'mustang_depot.db'

ENTERPRISES = [
    {
        "name": "ТЧЭ-20 Костанайское эксплуатационное локомотивное депо",
        "type": "локомотивное_депо",
        "region": "Костанайская область",
        "city": "Костанай",
        "status": "активный",
        "notes": "КТЖ-Грузовые перевозки, крупный клиент"
    },
    {
        "name": "ТОО Топливный склад Костанай",
        "type": "топливный_склад",
        "region": "Костанайская область",
        "city": "Костанай",
        "status": "активный",
        "notes": "Ключевой партнёр по топливу"
    },
    {
        "name": "Эксплуатационное локомотивное депо Тобол",
        "type": "локомотивное_депо",
        "region": "Костанайская область",
        "city": "Тобол",
        "status": "активный",
        "notes": "КТЖ"
    },
    {
        "name": "Костанайский элеватор",
        "type": "элеватор",
        "region": "Костанайская область",
        "city": "Костанай",
        "status": "активный",
        "notes": "Хранение зерна"
    },
    {
        "name": "ВЧД-19 Костанайское эксплуатационное вагонное депо",
        "type": "вагонное_депо",
        "region": "Костанайская область",
        "city": "Костанай",
        "status": "активный",
        "notes": "КТЖ"
    }
]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS enterprises (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT,
        region TEXT,
        city TEXT,
        status TEXT,
        notes TEXT,
        created_at TEXT,
        updated_at TEXT
    )
    ''')
    conn.commit()
    conn.close()
    print("✅ База инициализирована")

def populate_data():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now = datetime.datetime.now().isoformat()
    for ent in ENTERPRISES:
        cursor.execute('''
        INSERT OR IGNORE INTO enterprises 
        (name, type, region, city, status, notes, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ent["name"], ent["type"], ent["region"], ent["city"],
              ent["status"], ent["notes"], now, now))
    conn.commit()
    conn.close()
    print(f"✅ Загружено {len(ENTERPRISES)} предприятий")

def show_stats():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM enterprises")
    count = cursor.fetchone()[0]
    print(f"📊 В базе сейчас {count} предприятий")
    cursor.execute("SELECT type, COUNT(*) FROM enterprises GROUP BY type")
    print("По типам:")
    for row in cursor.fetchall():
        print(f"   {row[0]}: {row[1]}")
    conn.close()

if __name__ == "__main__":
    init_db()
    populate_data()
    show_stats()
    print("\n🎉 Матрица начала наполняться. Запускай бота и проверяй вывод!")
