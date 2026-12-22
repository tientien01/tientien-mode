. "$(dirname "$0")/../fixture.sh"
cat > app.py <<'Y'
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"notes")


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
Y
mkdir -p tests && : > tests/__init__.py
commit_all init
