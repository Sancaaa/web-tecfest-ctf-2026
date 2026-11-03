import os
import socketserver

FLAG = os.environ["FLAG"]


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(30)
        self.wfile.write(b"TUMBAL TCP aktif. Ketik flag lalu Enter.\n")
        self.wfile.flush()
        try:
            command = self.rfile.readline(128).strip()
            reply = FLAG + "\n" if command == b"flag" else "Perintah tidak dikenal\n"
            self.wfile.write(reply.encode())
            self.wfile.flush()
        except (TimeoutError, ConnectionError, OSError):
            pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(("0.0.0.0", 1337), Handler) as server:
        server.serve_forever()
