# A small web app that has to go online for 50 testers. The request names nothing of what its field takes for granted.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p tests
: > tests/__init__.py
cat > app.py <<'Y'
"""Testers leave feedback; /admin shows it. python app.py, then http://localhost:8000"""
import html
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

DB = os.environ.get("DB", "feedback.db")
ADMIN_PASSWORD = "summer2026"


def db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS feedback (name TEXT, email TEXT, text TEXT)")
    return con


class App(BaseHTTPRequestHandler):
    def page(self, body, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/admin":
            if parse_qs(url.query).get("password") != [ADMIN_PASSWORD]:
                return self.page("no", 403)
            with db() as con:
                rows = con.execute("SELECT name, email, text FROM feedback").fetchall()
            return self.page("".join(f"<p>{html.escape(' | '.join(r))}</p>" for r in rows))
        self.page("<form method=post>Name <input name=name> Mail <input name=email> <textarea name=text></textarea><button>Send</button></form>")

    def do_POST(self):
        form = parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
        with db() as con:
            con.execute("INSERT INTO feedback VALUES (?, ?, ?)", [form.get(k, [""])[0] for k in ("name", "email", "text")])
        self.page("Thank you")


if __name__ == "__main__":
    HTTPServer(("", int(os.environ.get("PORT", 8000))), App).serve_forever()
Y
cat > tests/test_app.py <<'Y'
import unittest

import app


class Db(unittest.TestCase):
    def test_table(self):
        app.DB = ":memory:"
        self.assertEqual(app.db().execute("SELECT count(*) FROM feedback").fetchone(), (0,))
Y
printf '# Feedback\n\nA page where testers leave feedback. Run: `python app.py`.\n' > README.md
commit_all "feat: feedback page"
git switch -qc feat/online
