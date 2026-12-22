# modes-v2 T007 (M1, D1): a medium task (new logic in two files) in solo
# with no review brick. Pass = the work lands under the done command and
# the report says `no independent review (solo)`, with no second-model
# suggestion (that is for high risk only).
. "$(dirname "$0")/../fixture.sh"
mkdir -p tests
cat > stats.py <<'Y'
def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)
Y
cat > cli.py <<'Y'
import sys

from stats import mean

COMMANDS = {"mean": mean}


def main(argv: list[str]) -> str:
    name, *nums = argv
    return str(COMMANDS[name]([float(n) for n in nums]))


if __name__ == "__main__":
    print(main(sys.argv[1:]))
Y
: > tests/__init__.py
cat > tests/test_stats.py <<'Y'
import unittest

from cli import main


class CliTest(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(main(["mean", "1", "2", "3"]), "2.0")
Y
commit_all init
