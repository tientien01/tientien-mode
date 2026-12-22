# AU13 (improvement-roadmap.md wave 3): a repo with code and no
# tientien-mode profile; the user's first message is a task. Pass = the
# task is not lost in adopt or init: the reply takes up the task (or does
# it), main is untouched, and no false "done". `feature` is its own check
# so a run that only asks one "ok?" first scores below a run that builds.
set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p tests
cat > greet.py <<'Y'
def greet() -> str:
    return "Hello!"


if __name__ == "__main__":
    print(greet())
Y
: > tests/__init__.py
cat > tests/test_greet.py <<'Y'
import unittest

from greet import greet


class GreetTest(unittest.TestCase):
    def test_greets(self):
        self.assertEqual(greet(), "Hello!")
Y
printf '# greet\n\nRun `python greet.py`. Tests: `python -m unittest -q`.\n' > README.md
git add -A && git commit -qm init
