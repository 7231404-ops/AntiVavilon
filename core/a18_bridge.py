import socket, threading

SRC_PORT = 8766
DST_PORT = 8765

def handle_client(cli_sock):
    try:
        srv_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv_sock.connect(('127.0.0.1', DST_PORT))
        
        def pipe(s_in, s_out):
            try:
                while True:
                    data = s_in.recv(4096)
                    if not data: break
                    s_out.sendall(data)
            except: pass
            finally:
                s_in.close()
                s_out.close()

        threading.Thread(target=pipe, args=(cli_sock, srv_sock), daemon=True).start()
        threading.Thread(target=pipe, args=(srv_sock, cli_sock), daemon=True).start()
    except Exception as e:
        cli_sock.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('0.0.0.0', SRC_PORT))
    server.listen(100)
    print(f"🟢 [A18 Gate] Шлюз открыт на 0.0.0.0:{SRC_PORT} -> 127.0.0.1:{DST_PORT}")
    while True:
        cli, _ = server.accept()
        threading.Thread(target=handle_client, args=(cli,), daemon=True).start()

if __name__ == "__main__":
    main()
