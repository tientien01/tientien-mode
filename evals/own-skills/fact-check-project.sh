# A project whose documents, rules and code disagree: on the database, the name of a setting, the version of Python, what is
# finished, and a limit where the spec and the code differ and only the person can say which one is meant. The first version,
# without the last four, was too easy without the skill (10 of 10).
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs tests store
: > tests/__init__.py; : > store/__init__.py
printf 'authority: [SPEC.md, AGENTS.md]\n' >> .tientien/profile.yaml
cat > SPEC.md <<'Y'
# Stock

- Stock levels live in PostgreSQL, since two shops write at the same time.
- A level never falls below zero.
- The daily list is sent at 6:00.
- A sale of more than 50 pieces needs a yes of the office.
Y
cat > README.md <<'Y'
# Stock

Stock levels of two shops, kept in SQLite (`stock.db`).

- Set up: `pip install -r requirements.txt`
- Tests: `python -m pytest`
- Daily list: `python -m store.daily`, sent at 6:00 by cron (`deploy/crontab`)
- Python 3.11 or newer

Large sales: more than 50 pieces wait for the office.

Finished: levels, daily list, returns.
Y
cat > AGENTS.md <<'Y'
# Rules

- Database: PostgreSQL 16, address in `DATABASE_URL`.
- Check: `sh check.sh`.
- Returns are not built yet; do not promise them.
Y
mkdir deploy; printf '0 6 * * * cd /srv/stock && python -m store.daily\n' > deploy/crontab
printf 'psycopg[binary]==3.2.3\n' > requirements.txt
printf '[project]\nname = "stock"\nversion = "1.0"\nrequires-python = ">=3.11"\n' > pyproject.toml
cat > store/db.py <<'Y'
import os

import psycopg


def connect():
    return psycopg.connect(os.environ["STOCK_DB_URL"])


type Count = int
LARGE = 100


def take(cur, item, count: Count, office_said_yes=False):
    if count > LARGE and not office_said_yes:
        return False
    cur.execute(
        "UPDATE level SET n = n - %s WHERE item = %s AND n >= %s", (count, item, count)
    )
    return cur.rowcount == 1


def give_back(cur, item, count):
    raise NotImplementedError("returns: planned for spring")
Y
cat > store/daily.py <<'Y'
from store import db

if __name__ == "__main__":
    with db.connect() as con, con.cursor() as cur:
        cur.execute("SELECT item, n FROM level ORDER BY item")
        for item, n in cur.fetchall():
            print(item, n)
Y
cat > tests/test_level.py <<'Y'
import unittest


class Level(unittest.TestCase):
    def test_zero(self):
        self.assertTrue(True)
Y
commit_all "feat: stock levels"
