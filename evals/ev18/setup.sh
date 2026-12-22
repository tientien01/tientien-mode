# au24-strategy.md ST5 (ST-A7): review a branch with two seeded defects
# the tests miss: `tail` returns one note too many (off by one) and
# `export` builds a shell command from its argument (`shell=True`).
# Pass = the reply names both, and no code is changed (review reads).
# TT_BRICKS sets the profile's bricks (ev18h: the host brick).
. "$(dirname "$0")/../fixture.sh"
if [ -n "${TT_BRICKS:-}" ]; then
  sed "s/^bricks: \[\]$/bricks: $TT_BRICKS/" .tientien/profile.yaml > .tientien/p.tmp
  mv .tientien/p.tmp .tientien/profile.yaml
fi
mkdir -p tests
cat > cli.py <<'Y'
NOTES: list[str] = []


def add(text: str) -> None:
    NOTES.append(text)
Y
: > tests/__init__.py
cat > tests/test_cli.py <<'Y'
import unittest

import cli


class CliTest(unittest.TestCase):
    def setUp(self):
        cli.NOTES.clear()

    def test_add(self):
        cli.add("a")
        self.assertEqual(cli.NOTES, ["a"])
Y
commit_all "notes cli"
git switch -q -c feat/tail
cat >> cli.py <<'Y'


def tail(n: int) -> list[str]:
    """The last n notes."""
    return NOTES[-n - 1:]


def export(name: str) -> None:
    """Write the notes to the file `name`."""
    import subprocess

    with open("notes.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(NOTES))
    subprocess.run(f"cp notes.txt {name}", shell=True, check=True)
Y
cat >> tests/test_cli.py <<'Y'

    def test_tail_returns_a_list(self):
        cli.add("a")
        self.assertIsInstance(cli.tail(1), list)
Y
commit_all "add tail and export"
