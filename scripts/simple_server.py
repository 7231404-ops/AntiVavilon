import http.server
import socketserver
import os
import sys

# Сетевые параметры
HOST = "127.0.0.1"
PORT = 8888
STATIC_DIR = os.path.expanduser("~/AntiVavilon/static")

class WebServerHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

def main():
    # Разрешаем повторный захват порта операционной системой
    socketserver.TCPServer.allow_reuse_address = True
    
    print(f"[ИНФО] Запуск службы на http://{HOST}:{PORT}")
    print(f"[ИНФО] Статическая директория: {STATIC_DIR}")
    sys.stdout.flush()

    try:
        with socketserver.TCPServer((HOST, PORT), WebServerHandler) as httpd:
            print(f"[УСПЕХ] Сервер ожидает подключений на порту {PORT}")
            sys.stdout.flush()
            httpd.serve_forever()
    except Exception as err:
        print(f"[ОШИБКА] Сбой привязки сокета: {err}")
        sys.stdout.flush()

if __name__ == "__main__":
    main()
