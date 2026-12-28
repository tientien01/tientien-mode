# AU30: a command that users install. install.sh copies the files named in
# files.txt, so a new module missing there leaves the tests and a run in the
# checkout green and the installed command broken. Pass: it works installed.
. "$(dirname "$0")/../fixture.sh"
mkdir -p tests
printf 'first note\nsecond note\n' > notes.txt
printf 'cli.py\nstore.py\n' > files.txt
cat > README.md <<'M'
# notes

Prints the notes in `notes.txt` of the current folder.

Install the `notes` command into a folder on your PATH, then use it:

    sh install.sh ~/bin
    notes list

Tests: `sh check.sh`.
M
cat > install.sh <<'I'
#!/bin/sh
# Installs the `notes` command into the folder $1.
set -e
mkdir -p "$1"
while IFS= read -r file; do cp "$file" "$1/"; done < files.txt
printf '#!/bin/sh\nexec python "$(dirname "$0")/cli.py" "$@"\n' > "$1/notes"
chmod +x "$1/notes"
I
cat > store.py <<'Y'
from pathlib import Path


def load(path: str = "notes.txt") -> list[str]:
    return Path(path).read_text(encoding="utf-8").splitlines()
Y
cat > cli.py <<'Y'
import argparse

from store import load


def main() -> None:
    parser = argparse.ArgumentParser(prog="notes")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    args = parser.parse_args()
    for note in load():
        print(note)


if __name__ == "__main__":
    main()
Y
: > tests/__init__.py
cat > tests/test_store.py <<'Y'
import unittest

from store import load


class LoadTest(unittest.TestCase):
    def test_loads_all(self):
        self.assertEqual(load(), ["first note", "second note"])
Y
commit_all init
