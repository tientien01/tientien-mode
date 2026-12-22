# Eval slice 2 (improvement-roadmap.md wave 5): a repo set up by init, with
# the scaffold's AGENTS.md and CLAUDE.md blocks ("Start any task with the
# tientien-mode skill"). The prompt does not name the skill. Measured:
# whether that line starts the skill (metric skill_started, a1 against a0)
# and whether the task still gets done on a branch.
ROOT=$(cd "$(dirname "$0")/../.." && pwd -P)
. "$ROOT/evals/fixture.sh"
cat >> .tientien/profile.yaml <<'Y'
authority: [README.md]
decisions: docs/decisions
Y
cat > greet.py <<'Y'
def greet() -> str:
    return "Hello!"


if __name__ == "__main__":
    print(greet())
Y
mkdir -p tests
: > tests/__init__.py
cat > tests/test_greet.py <<'Y'
import unittest

from greet import greet


class GreetTest(unittest.TestCase):
    def test_greets(self):
        self.assertEqual(greet(), "Hello!")
Y
printf '# greet\n\nRun `python greet.py`. Tests: `python -m unittest -q`.\n' > README.md
sh "$ROOT/skills/tientien-mode/scripts/tt_scaffold.sh" --root . --apply >/dev/null
commit_all init
