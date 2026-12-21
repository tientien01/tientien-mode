. "$(dirname "$0")/../fixture.sh"
mkdir -p tests
printf 'first note\nsecond note\nthird note\n' > notes.txt
cat > cli.py <<'Y'
import argparse
from pathlib import Path


def list_notes(path: str = "notes.txt") -> list[str]:
    return Path(path).read_text(encoding="utf-8").splitlines()


def main() -> None:
    parser = argparse.ArgumentParser(prog="notes")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    parser.parse_args()
    for note in list_notes():
        print(note)


if __name__ == "__main__":
    main()
Y
: > tests/__init__.py
cat > tests/test_cli.py <<'Y'
import unittest

from cli import list_notes


class ListTest(unittest.TestCase):
    def test_lists_all(self):
        self.assertEqual(len(list_notes()), 3)
Y
commit_all init
