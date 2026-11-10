import sqlite3
import time
import urllib.request
import urllib.error
import sys

DB_PATH = '/data/data/com.termux/files/home/AntiVavilon/ofd_queue.db'
OFD_URL = 'https://httpbin.org/post' # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ URL ОФД

def sync_receipts():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        # Берем пачку чеков
        cursor.execute("SELECT id, payload FROM receipts WHERE status='QUEUED' LIMIT 10")
        rows = cursor.fetchall()

        for r_id, payload in rows:
            try:
                # Пытаемся отправить в ОФД
                req = urllib.request.Request(
                    OFD_URL, 
                    data=payload.encode('utf-8'), 
                    headers={'Content-Type': 'application/json'}
                )
                # Таймаут 5 секунд, чтобы не висеть
                with urllib.request.urlopen(req, timeout=5) as response:
                    if response.status == 200:
                        # Успех! Только теперь меняем статус
                        cursor.execute("UPDATE receipts SET status='SYNCED' WHERE id=?", (r_id,))
                        conn.commit()
                        print(f"[SYNC] Чек {r_id} успешно отправлен в ОФД", flush=True)
            except urllib.error.URLError as e:
                # Если ОФД недоступен — оставляем в очереди, ждем следующий круг
                print(f"[WAIT] ОФД недоступен ({e.reason}). Чек {r_id} остается в очереди.", flush=True)
                break # Прерываем цикл, чтобы не спамить
            except Exception as e:
                print(f"[ERR] Ошибка отправки чека {r_id}: {e}", flush=True)

        conn.close()
    except Exception as e:
        print(f"[DB_ERR] Ошибка базы: {e}", flush=True)

if __name__ == '__main__':
    print("[A18] Воркер синхронизации ОФД запущен...", flush=True)
    while True:
        sync_receipts()
        time.sleep(10) # Проверяем каждые 10 секунд
