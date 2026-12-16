import socket, threading
clients = []
def handle(c):
    while True:
        try:
            data = c.recv(4096)
            if not data:
                break
            for cl in clients:
                if cl != c:
                    try:
                        cl.sendall(data)
                    except Exception:
                        pass
        except Exception:
            break
    if c in clients:
        clients.remove(c)
    c.close()


srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(('0.0.0.0', 8080))
srv.listen(5)
print("Сервер запущено на 0.0.0.0:8080")

while True:
    c, addr = srv.accept()
    print(f"Підключився: {addr}")
    clients.append(c)
    threading.Thread(target=handle, args=(c,), daemon=True).start()