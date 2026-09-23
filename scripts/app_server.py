import http.server
import socketserver
import socket
import json
import sqlite3
import os
import sys
import csv
import io
from datetime import datetime

HOST = "127.0.0.1"
START_PORT = 8889
STATIC_DIR = os.path.expanduser("~/AntiVavilon/static")
DB_PATH = os.path.expanduser("~/AntiVavilon/data/mustang_depot.db")

def get_db_connection():
    """Создает подключение к SQLite с доступом к полям по именам колонок."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Проверяет структуру таблицы leads и добавляет недостающие поля."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(leads);")
    cols = [row["name"] for row in cur.fetchall()]
    
    if "name" not in cols:
        cur.execute("ALTER TABLE leads ADD COLUMN name TEXT;")
    if "phone" not in cols:
        cur.execute("ALTER TABLE leads ADD COLUMN phone TEXT;")
    if "created_at" not in cols:
        cur.execute("ALTER TABLE leads ADD COLUMN created_at TEXT;")
    if "status" not in cols:
        cur.execute("ALTER TABLE leads ADD COLUMN status TEXT DEFAULT 'new';")
        
    conn.commit()
    conn.close()

def save_lead(name, phone):
    """
    Сохраняет заявку. Если номер уже существует в базе,
    обновляет имя и дату существующего контакта без дублирования ID.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    # Нормализуем телефон: убираем пробелы и дефисы для точного поиска
    clean_phone = phone.strip().replace(" ", "").replace("-", "")

    # Проверяем наличие номера в базе
    cur.execute("SELECT user_id FROM leads WHERE REPLACE(REPLACE(phone, ' ', ''), '-', '') = ? LIMIT 1;", (clean_phone,))
    existing = cur.fetchone()

    if existing:
        lead_id = existing["user_id"]
        # Обновляем существующего клиента: актуализируем имя и время
        cur.execute(
            "UPDATE leads SET name = ?, created_at = ? WHERE user_id = ?;",
            (name, now, lead_id)
        )
        conn.commit()
        conn.close()
        return lead_id, False  # False означает, что это не новый лид, а обновление
    else:
        # Создаем новую запись
        cur.execute(
            "INSERT INTO leads (name, phone, status, created_at) VALUES (?, ?, 'new', ?);",
            (name, phone, now)
        )
        conn.commit()
        lead_id = cur.lastrowid
        conn.close()
        return lead_id, True  # True означает, что создан новый лид

def update_lead_status(lead_id, new_status):
    """Обновляет статус лида в базе данных."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE leads SET status = ? WHERE user_id = ?;",
        (new_status, lead_id)
    )
    conn.commit()
    conn.close()

def fetch_recent_leads(limit=10):
    """Возвращает список последних обращений."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id AS id, name, phone, status, created_at FROM leads ORDER BY user_id DESC LIMIT ?;",
        (limit,)
    )
    records = [dict(row) for row in cur.fetchall()]
    conn.close()
    return records

def export_leads_csv():
    """Формирует выгрузку всех лидов в формате CSV."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT user_id AS id, name, phone, status, created_at FROM leads ORDER BY user_id ASC;")
    rows = cur.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    writer.writerow(["ID", "Имя", "Телефон", "Статус", "Дата создания (UTC)"])

    for r in rows:
        writer.writerow([r["id"], r["name"] or "", r["phone"] or "", r["status"] or "", r["created_at"] or ""])

    return "\ufeff" + output.getvalue()

class MainHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def do_GET(self):
        """Обработка маршрутов GET."""
        if self.path == "/api/leads":
            try:
                leads = fetch_recent_leads()
                payload = json.dumps({"status": "success", "data": leads})
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(payload.encode("utf-8"))
            except Exception as err:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(err)}).encode("utf-8"))

        elif self.path == "/api/leads/export":
            try:
                csv_content = export_leads_csv()
                csv_bytes = csv_content.encode("utf-8")

                self.send_response(200)
                self.send_header("Content-Type", "text/csv; charset=utf-8")
                self.send_header("Content-Disposition", 'attachment; filename="mustang_leads.csv"')
                self.send_header("Content-Length", str(len(csv_bytes)))
                self.end_headers()
                self.wfile.write(csv_bytes)
                print("[ЭКСПОРТ] База данных лидов успешно выгружена в CSV.")
                sys.stdout.flush()
            except Exception as err:
                self.send_response(500)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.end_headers()
                self.wfile.write(f"Ошибка формирования CSV: {err}".encode("utf-8"))
        else:
            super().do_GET()

    def do_POST(self):
        """Обработка маршрутов POST (сохранение лида и изменение статуса)."""
        content_length = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_length).decode("utf-8")

        if self.path == "/api/lead":
            try:
                data = json.loads(post_body)
                name = str(data.get("name", "")).strip()
                phone = str(data.get("phone", "")).strip()

                if not name or not phone:
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(json.dumps({"status": "error", "message": "Имя и телефон обязательны"}).encode("utf-8"))
                    return

                lead_id, is_new = save_lead(name, phone)
                
                action_text = "СОЗДАН НОВЫЙ ЛИД" if is_new else "ДАННЫЕ ЛИДА ОБНОВЛЕНЫ (ПОВТОР)"
                print(f"\n[{action_text}] ID: #{lead_id} | Имя: {name} | Тел: {phone}")
                sys.stdout.flush()

                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                resp = {"status": "success", "lead_id": lead_id, "is_new": is_new}
                self.wfile.write(json.dumps(resp).encode("utf-8"))

            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode("utf-8"))

        elif self.path == "/api/lead/status":
            try:
                data = json.loads(post_body)
                lead_id = int(data.get("id"))
                new_status = str(data.get("status", "processed"))

                update_lead_status(lead_id, new_status)
                print(f"[СТАТУС ОБНОВЛЕН] Лид #{lead_id} -> {new_status}")
                sys.stdout.flush()

                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "success"}).encode("utf-8"))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

    def server_bind(self):
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        super().server_bind()

def run():
    init_db()
    current_port = START_PORT
    httpd = None

    while current_port < START_PORT + 10:
        try:
            httpd = ReusableTCPServer((HOST, current_port), MainHandler)
            break
        except OSError:
            current_port += 1

    if httpd is None:
        print("[ОШИБКА] Нет доступных портов.")
        return

    print("=" * 60)
    print(f" 🚀 СЕРВЕР С АНТИ-ДУБЛИКАЦИЕЙ ЛИДОВ ЗАПУЩЕН")
    print(f" Адрес: http://{HOST}:{current_port}")
    print(f" База данных: {DB_PATH}")
    print("=" * 60)
    print("Ожидание действий... Нажмите Ctrl + C для остановки\n")
    sys.stdout.flush()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[ИНФО] Сервер остановлен пользователем.")
    finally:
        httpd.server_close()

if __name__ == "__main__":
    run()
