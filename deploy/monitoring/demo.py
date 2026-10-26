"""Connectivity test services, not competition challenges."""
import http.server
import socketserver
import threading


class Web(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        content = b"TECART monitoring test: HTTP challenge reached.\n"
        self.send_response(404 if self.path.split("?", 1)[0] == "/missing" else 200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, *args):
        pass


class TCP(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(60)
        self.wfile.write(b"TECART monitoring test. Send one line:\n")
        self.wfile.flush()
        self.wfile.write(b"Received: " + self.rfile.readline(4096))


class TCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    tcp = TCPServer(("0.0.0.0", 31337), TCP)
    threading.Thread(target=tcp.serve_forever, daemon=True).start()
    http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Web).serve_forever()
