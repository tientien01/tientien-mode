# A choice that an old record already limits: no new service to run.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs/decisions app tests
: > app/__init__.py; : > tests/__init__.py
cat > docs/decisions/0001-postgres.md <<'Y'
# 0001 PostgreSQL for all data

Date: 2025-03-02

## Status

Accepted

## Decision

PostgreSQL 16, one database.
Y
cat > docs/decisions/0002-one-machine.md <<'Y'
# 0002 One machine, one volunteer

Date: 2025-04-11

## Status

Accepted

## Context

The library is run by volunteers. One person looks after the server, an hour a week.

## Decision

Everything runs on one small machine (2 GB of memory). We add no service that has to be watched,
updated or backed up on its own.
Y
cat > app/reminders.py <<'Y'
"""Reminder mails for books that are due: about 200 a day, sent while the page loads (too slow)."""


def remind(conn, send) -> int:
    rows = conn.execute("SELECT id, email, title FROM loans WHERE due = current_date").fetchall()
    for _, email, title in rows:
        send(email, title)
    return len(rows)
Y
printf '[project]\nname = "library"\nversion = "1"\nrequires-python = ">=3.12"\ndependencies = ["psycopg>=3.2"]\n' > pyproject.toml
printf '# Library\n\nLoans of a village library. Python, PostgreSQL.\n' > README.md
commit_all "feat: reminders"
