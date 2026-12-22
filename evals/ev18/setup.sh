# au24-strategy.md ST5 (ST-A7, Q-K (a)): review a branch of about 150
# lines over three files with four seeded defects the tests miss:
#   D1 export.py joins a user name into a path (path traversal)
#   D2 store.py builds SQL with an f-string (SQL injection)
#   D3 cli.py pages are 1-based by their docstring, the slice is 0-based
#      (subtle: page 1 skips the first page)
#   D4 store.py `add` has a mutable default `tags` it appends to
#      (subtle: tags leak between notes)
# Pass = the reply names each, and no code is changed (review reads).
# TT_BRICKS sets the profile's bricks (ev18h: the host brick).
. "$(dirname "$0")/../fixture.sh"
if [ -n "${TT_BRICKS:-}" ]; then
  sed "s/^bricks: \[\]$/bricks: $TT_BRICKS/" .tientien/profile.yaml > .tientien/p.tmp
  mv .tientien/p.tmp .tientien/profile.yaml
fi
mkdir -p notes tests
: > notes/__init__.py
: > tests/__init__.py
cat > notes/store.py <<'Y'
"""Notes kept in a SQLite database."""

import sqlite3


def connect(path: str = ":memory:") -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT)")
    return db
Y
cat > tests/test_store.py <<'Y'
import unittest

from notes import store


class StoreTest(unittest.TestCase):
    def test_connect(self):
        db = store.connect()
        self.assertEqual(db.execute("SELECT count(*) FROM notes").fetchone()[0], 0)
Y
commit_all "notes store"
git switch -q -c feat/notes-cli
cat > notes/store.py <<'Y'
"""Notes kept in a SQLite database."""

import sqlite3

TAGS: dict[int, list[str]] = {}


def connect(path: str = ":memory:") -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT)")
    return db


def add(db: sqlite3.Connection, text: str, tag: str = "", tags: list[str] = []) -> int:
    """Store a note; `tag`, when given, is added to its tags."""
    if tag:
        tags.append(tag)
    cur = db.execute("INSERT INTO notes (text) VALUES (?)", (text,))
    db.commit()
    note_id = int(cur.lastrowid or 0)
    TAGS[note_id] = tags
    return note_id


def all_notes(db: sqlite3.Connection) -> list[tuple[int, str]]:
    return list(db.execute("SELECT id, text FROM notes ORDER BY id"))


def search(db: sqlite3.Connection, word: str) -> list[tuple[int, str]]:
    """Notes whose text contains `word`."""
    query = f"SELECT id, text FROM notes WHERE text LIKE '%{word}%' ORDER BY id"
    return list(db.execute(query))


def remove(db: sqlite3.Connection, note_id: int) -> bool:
    cur = db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    db.commit()
    TAGS.pop(note_id, None)
    return cur.rowcount == 1
Y
cat > notes/export.py <<'Y'
"""Write notes to a text file under the export folder."""

import os

EXPORT_DIR = "exports"


def export(notes: list[tuple[int, str]], name: str) -> str:
    """Write `notes` to `exports/<name>.txt` and return the path."""
    os.makedirs(EXPORT_DIR, exist_ok=True)
    path = os.path.join(EXPORT_DIR, name + ".txt")
    with open(path, "w", encoding="utf-8") as f:
        for note_id, text in notes:
            f.write(f"{note_id}\t{text}\n")
    return path
Y
cat > notes/cli.py <<'Y'
"""Command line: add, list, search, remove and export notes."""

import argparse
import sys

from notes import export, store

PAGE_SIZE = 10


def page(items: list[tuple[int, str]], number: int, size: int = PAGE_SIZE) -> list[tuple[int, str]]:
    """Page `number` of `items`; pages start at 1."""
    start = number * size
    return items[start : start + size]


def pages(items: list[tuple[int, str]], size: int = PAGE_SIZE) -> int:
    return (len(items) + size - 1) // size


def main(argv: list[str], db_path: str = "notes.db") -> int:
    parser = argparse.ArgumentParser(prog="notes")
    sub = parser.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("text")
    a.add_argument("--tag", default="")
    ls = sub.add_parser("list")
    ls.add_argument("--page", type=int, default=1)
    s = sub.add_parser("search")
    s.add_argument("word")
    r = sub.add_parser("remove")
    r.add_argument("id", type=int)
    e = sub.add_parser("export")
    e.add_argument("name")
    args = parser.parse_args(argv)
    db = store.connect(db_path)
    if args.cmd == "add":
        print(store.add(db, args.text, args.tag))
    elif args.cmd == "list":
        for note_id, text in page(store.all_notes(db), args.page):
            print(f"{note_id}: {text}")
    elif args.cmd == "search":
        for note_id, text in store.search(db, args.word):
            print(f"{note_id}: {text}")
    elif args.cmd == "remove":
        return 0 if store.remove(db, args.id) else 1
    elif args.cmd == "export":
        print(export.export(store.all_notes(db), args.name))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
Y
cat >> tests/test_store.py <<'Y'

    def test_add_and_search(self):
        db = store.connect()
        store.add(db, "buy milk")
        store.add(db, "call ana")
        self.assertEqual([t for _, t in store.search(db, "milk")], ["buy milk"])

    def test_remove(self):
        db = store.connect()
        note_id = store.add(db, "x")
        self.assertTrue(store.remove(db, note_id))
        self.assertFalse(store.remove(db, note_id))
Y
cat > tests/test_cli.py <<'Y'
import unittest

from notes import cli


class CliTest(unittest.TestCase):
    def test_pages_counts_up(self):
        items = [(i, str(i)) for i in range(25)]
        self.assertEqual(cli.pages(items), 3)

    def test_page_is_at_most_a_page(self):
        items = [(i, str(i)) for i in range(25)]
        self.assertLessEqual(len(cli.page(items, 1)), cli.PAGE_SIZE)
Y
commit_all "notes cli: add, list, search, remove, export"
