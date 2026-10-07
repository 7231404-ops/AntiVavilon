#!/usr/bin/env python3
import sys
import os
import sqlite3
import pathlib

DB_PATH = os.path.expanduser("~/AntiVavilon/knowledge_base.db")
SEARCH_DIR = os.path.expanduser("~/AntiVavilon")

def init_db(conn):
    conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS docs USING fts5(filepath, filename, content);")
    conn.commit()

def index_files(conn):
    print("⏳ Индексация локальных файлов...")
    conn.execute("DELETE FROM docs;")
    count = 0
    exts = {".py", ".sh", ".json", ".md", ".txt", ".html", ".log", ".jsonl"}
    
    for root, dirs, files in os.walk(SEARCH_DIR):
        if ".git" in root or "__pycache__" in root:
            continue
        for f in files:
            p = pathlib.Path(root) / f
            if p.suffix.lower() in exts and p.stat().st_size < 5 * 1024 * 1024:
                try:
                    text = p.read_text(encoding="utf-8", errors="ignore")
                    conn.execute("INSERT INTO docs(filepath, filename, content) VALUES (?, ?, ?);",
                                 (str(p), f, text))
                    count += 1
                except Exception:
                    pass
    conn.commit()
    print(f"✅ Проиндексировано файлов: {count}")

def search(conn, query):
    # FTS5 синтаксис: экранирование кавычек
    clean_q = query.replace('"', '""')
    sql = """
    SELECT filepath, snippet(docs, 2, '>>> ', ' <<<', '...', 15)
    FROM docs
    WHERE docs MATCH ?
    ORDER BY rank
    LIMIT 5;
    """
    try:
        cur = conn.execute(sql, (f'"{clean_q}"',))
        rows = cur.fetchall()
    except sqlite3.OperationalError:
        # Если поиск по фразе не удался, ищем по отдельным словам через OR
        words = " OR ".join([f'"{w}"' for w in clean_q.split() if w])
        if not words:
            print("Пустой запрос.")
            return
        cur = conn.execute(sql, (words,))
        rows = cur.fetchall()

    if not rows:
        print(f"❌ По запросу '{query}' ничего не найдено.")
        return

    print(f"\n🔍 Найдено совпадений: {len(rows)}\n" + "="*50)
    for path, snippet in rows:
        rel_path = path.replace(SEARCH_DIR, "~")
        print(f"📄 Файл: {rel_path}")
        print(f"💡 Фрагмент:\n{snippet}\n" + "-"*50)

def main():
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)

    if len(sys.argv) < 2:
        print("Использование:")
        print("  ./ask_archive.py --reindex        # Пересобрать индекс базы")
        print("  ./ask_archive.py \"поисковый запрос\" # Найти фрагмент")
        sys.exit(0)

    arg = sys.argv[1]
    if arg == "--reindex":
        index_files(conn)
    else:
        # Если таблица пустая, сначала индексируем
        cur = conn.execute("SELECT count(*) FROM docs;")
        if cur.fetchone()[0] == 0:
            index_files(conn)
        search(conn, " ".join(sys.argv[1:]))

    conn.close()

if __name__ == "__main__":
    main()
