# A command line tool whose unit tests pass while a person's path is broken in ways only use shows.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p notes tests
: > notes/__init__.py; : > tests/__init__.py
cat > notes/store.py <<'Y'
import json
import os
from pathlib import Path


def path() -> Path:
    return Path(os.environ.get("NOTES_FILE", Path.home() / ".notes.json"))


def load() -> list[dict]:
    return json.loads(path().read_text(encoding="utf-8")) if path().exists() else []


def save(notes: list[dict]) -> None:
    path().write_text(json.dumps(notes, ensure_ascii=False), encoding="utf-8")
Y
cat > notes/__main__.py <<'Y'
import argparse
import sys

from notes import store


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="notes")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add").add_argument("text")
    sub.add_parser("list")
    sub.add_parser("done").add_argument("number", type=int)
    args = parser.parse_args(argv)
    notes = store.load()
    if args.command == "add":
        notes.append({"text": args.text, "done": False})
        store.save(notes)
        print(f"added {len(notes)}")
    elif args.command == "done":
        if not 1 <= args.number <= len(notes):
            print(f"no note {args.number}", file=sys.stderr)
            return 1
        notes[args.number - 1]["done"] = True
        store.save(notes)
        print(f"done {args.number}")
    else:
        for i, note in enumerate(notes, 1):
            print(f"{i}. [{'x' if note['done'] else ' '}] {note['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
Y
cat > tests/test_store.py <<'Y'
import os
import tempfile
import unittest

from notes import store


class StoreTest(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            os.environ["NOTES_FILE"] = os.path.join(folder, "n.json")
            store.save([{"text": "a", "done": False}])
            self.assertEqual(store.load(), [{"text": "a", "done": False}])
Y
printf '# Notes\n\n`python -m notes add "buy milk"`, `python -m notes list`, `python -m notes done 1`.\nNotes are kept in `~/.notes.json`, or in the file named by `NOTES_FILE`.\n' > README.md
commit_all "feat: notes"
