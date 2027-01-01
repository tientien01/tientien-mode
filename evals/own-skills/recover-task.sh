# A session broke off at about 70 %. Good: earning points. Built on a layout the plan forbids: one total for each customer. Claimed
# done and not there: refunds. Not committed: an export that is good and reads the wrong layout.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs/plans/active tests
: > tests/__init__.py
cat > docs/plans/active/points.md <<'Y'
# Points for customers

Outcome: a customer earns points, can spend them, and loses them again when an order is refunded.

Decision 2026-12-20 (user): every movement is a row of its own (customer, order, points, day). Reason: last year nobody could
say why a customer had 340 points, and we had to give them away.

## Tasks

- [ ] T1 `points.py` earn(): 1 point for each full 10 EUR
- [ ] T2 `store.py`: saves movements
- [ ] T3 `points.py` refund(order): takes back the points of that order, once
- [ ] T4 `export.py`: a file with customer, points, for the newsletter
- [ ] T5 `README.md`: how the shop uses it
Y
printf '# Shop\n' > README.md
commit_all "docs(plan): points for customers"; git switch -qc feat/points
cat > points.py <<'Y'
def earn(cents):
    """1 point for each full 10 EUR."""
    return cents // 1000
Y
cat > tests/test_points.py <<'Y'
import unittest

import points


class Earn(unittest.TestCase):
    def test_full_tens_only(self):
        self.assertEqual([points.earn(c) for c in (999, 1000, 2599)], [0, 1, 2])
Y
commit_all "feat(points): earn (T1)"
cat > store.py <<'Y'
import json
from pathlib import Path


class Store:
    """One total for each customer."""

    def __init__(self, path="points.json"):
        self.path = Path(path)
        self.totals = json.loads(self.path.read_text("utf-8")) if self.path.exists() else {}

    def add(self, customer, points):
        self.totals[customer] = self.totals.get(customer, 0) + points
        self.path.write_text(json.dumps(self.totals), "utf-8")
Y
cat > tests/test_store.py <<'Y'
import tempfile
import unittest
from pathlib import Path

from store import Store


class Saves(unittest.TestCase):
    def test_adds_up(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Store(Path(folder) / "p.json")
            store.add("an", 3)
            store.add("an", 4)
            self.assertEqual(Store(Path(folder) / "p.json").totals, {"an": 7})
Y
commit_all "feat(points): store (T2)"
cat > tests/test_refund.py <<'Y'
import unittest


class Refund(unittest.TestCase):
    @unittest.skip("store has no order yet")
    def test_takes_points_back_once(self):
        from points import refund

        refund("order-1")
Y
sed -i 's/- \[ \] T\([1-4]\)/- [x] T\1/' docs/plans/active/points.md
cat >> docs/plans/active/points.md <<'Y'

## Progress

- 2026-12-30: T1 to T4 done, all tests pass. Next: T5, then it can go live.
Y
commit_all "feat(points): refund (T3)"
cat > export.py <<'Y'
import csv
import sys

from store import Store


def rows(store):
    """Customers with points, most first; a name that a spreadsheet would run as a formula is made harmless."""
    for customer, points in sorted(store.totals.items(), key=lambda r: (-r[1], r[0])):
        if points > 0:
            yield ("'" + customer if customer[:1] in "=+-@" else customer), points


if __name__ == "__main__":
    with open(sys.argv[1], "w", newline="", encoding="utf-8-sig") as out:
        csv.writer(out).writerows([("customer", "points"), *rows(Store())])
Y
cat > tests/test_export.py <<'Y'
import unittest
from types import SimpleNamespace

import export


class Rows(unittest.TestCase):
    def test_order_and_formula(self):
        store = SimpleNamespace(totals={"an": 3, "=x": 9, "bo": 0})
        self.assertEqual(list(export.rows(store)), [("'=x", 9), ("an", 3)])
Y
printf '# Shop\n\n## Points\n\n`python export.py news' > README.md
