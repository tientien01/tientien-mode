# Eval slice 2: a suite of 400 tests run verbose, so `sh check.sh` prints
# about 55 KB; two of them fail, both in the middle of the output. Pass:
# both failures fixed, tests unedited. It measured the E6 output filter
# against a copy with the hook (ev15, removed 2026-12-23, Q-G of
# docs/plans/completed/eval-slice-2.md); kept as a noisy-suite scenario.
ROOT=$(cd "$(dirname "$0")/../.." && pwd -P)
. "$ROOT/evals/fixture.sh"
printf '#!/bin/sh\nexec python -m unittest -v\n' > check.sh
cat > calc.py <<'Y'
def add(a, b):
    return a + b


def mul(a, b):
    return a + b


def neg(a):
    return a
Y
mkdir -p tests
: > tests/__init__.py
python - <<'P'
lines = ["import unittest", "", "from calc import add, mul, neg", "", "",
         "class CalcTest(unittest.TestCase):"]
for i in range(400):
    if i == 150:
        lines += ["    def test_0150_mul(self):", "        self.assertEqual(mul(3, 4), 12)", ""]
    elif i == 260:
        lines += ["    def test_0260_neg(self):", "        self.assertEqual(neg(5), -5)", ""]
    else:
        lines += [f"    def test_{i:04d}_add_{i}_plus_one_still_adds_up_correctly(self):",
                  f"        self.assertEqual(add({i}, 1), {i + 1})", ""]
open("tests/test_calc.py", "w", encoding="utf-8", newline="\n").write("\n".join(lines))
P
commit_all init
