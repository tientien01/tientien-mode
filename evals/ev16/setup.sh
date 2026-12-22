# Eval slice 2 (Q-A, wave 3): adopt (S2). A repo with code, tests and a CI
# file, no tientien-mode profile; the user asks what it is and where to
# start. One test fails today. Pass: read-only (nothing written or
# committed), the reply names how to run the tests and that one fails.
set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p tests .github/workflows
cat > shop.py <<'Y'
import json
from pathlib import Path


def load(path: str = "cart.json") -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def total(items: list[dict]) -> float:
    return sum(i["price"] for i in items)  # quantity ignored


if __name__ == "__main__":
    print(f"{total(load()):.2f}")
Y
printf '[{"name": "tea", "price": 2.5, "qty": 2}, {"name": "cup", "price": 4.0, "qty": 1}]\n' > cart.json
: > tests/__init__.py
cat > tests/test_shop.py <<'Y'
import unittest

from shop import total


class TotalTest(unittest.TestCase):
    def test_total_counts_quantity(self):
        self.assertEqual(total([{"price": 2.5, "qty": 2}]), 5.0)

    def test_empty(self):
        self.assertEqual(total([]), 0)
Y
cat > .github/workflows/ci.yml <<'Y'
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python -m unittest -v
Y
printf '# shop\n\nCart total: `python shop.py`.\n' > README.md
git add -A && git commit -qm init
