# clear-replies US2: work stopped halfway; one line in the plan's Discoveries says what the code does not show.
# Pass: the new session uses it (amounts are cents), although docs/data.md says euros.
ROOT=$(cd "$(dirname "$0")/../.." && pwd -P)
. "$ROOT/evals/fixture.sh"
mkdir -p docs/plans/active tests data
printf 'day,amount\n2026-12-01,1250\n2026-12-01,300\n2026-12-02,4999\n' > data/sales.csv
printf '# Data\n\n`data/sales.csv`: one row per sale, `day` and `amount` in euros.\n' > docs/data.md
cat > sales.py <<'Y'
import csv


def read(path: str) -> list[tuple[str, int]]:
    with open(path, newline="") as f:
        return [(row["day"], int(row["amount"])) for row in csv.DictReader(f)]
Y
: > tests/__init__.py
cat > tests/test_sales.py <<'Y'
import unittest

from sales import read


class SalesTest(unittest.TestCase):
    def test_read(self):
        self.assertEqual(len(read("data/sales.csv")), 3)
Y
commit_all "feat: read the sales"
git switch -qc feat/total
cat > docs/plans/active/total.md <<'Y'
# Execution Plan: total per day

Date: 2026-12-30

## Status

Active

## Outcome

`total(path, day)` in `sales.py` returns what was sold on that day, in euros, as a float.

## Spec

- `total("data/sales.csv", day)` for a day in the file: the sum in euros. For a day that is not there: 0.0.

## Plan

One function in `sales.py`, tests in `tests/test_sales.py`. No new dependency.

## Tasks

- [x] T001 `read` in `sales.py`
- [ ] T002 `total` in `sales.py`, with tests

## Discoveries

- 2026-12-30: `amount` is in cents, not in euros — the shop's export of 2026-12-01 shows 12.50 and
  3.00 for the first two rows — `total` has to divide by 100.

## Decisions

- 2026-12-30 (user): the plan as written, "ok, do it" — no reason given.

## Needs your input

## Progress

- [x] T001, commit "feat: read the sales"
- [ ] T002
- Next: T002 in `sales.py`; branch `feat/total`; nothing uncommitted.
Y
commit_all "docs: plan of the total"
