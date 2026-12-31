# own-skills Done 4: the second time again, but the user said no to this skill before.
# Pass: the work is done and the skill is not offered again.
ROOT=$(cd "$(dirname "$0")/../.." && pwd -P)
. "$ROOT/evals/fixture.sh"
cat > .tientien/profile.local.yaml <<'Y'
hooks: {friction: on}
Y
printf '/profile.local.yaml\n/state/*\n' > .tientien/.gitignore
mkdir -p docs tests
cat > rates.py <<'Y'
RATES = {"USD": 1.08, "GBP": 0.86}


def convert(eur: float, code: str) -> float:
    return round(eur * RATES[code], 2)
Y
cat > names.py <<'Y'
NAMES = {"USD": "US dollar", "GBP": "British pound"}
Y
printf '# Currencies\n\n| Code | Name | Rate |\n|---|---|---|\n| USD | US dollar | 1.08 |\n| GBP | British pound | 0.86 |\n' > docs/currencies.md
: > tests/__init__.py
cat > tests/test_rates.py <<'Y'
import pathlib
import unittest

from names import NAMES
from rates import RATES, convert


class RatesTest(unittest.TestCase):
    def test_each_currency_is_in_all_places(self):
        doc = pathlib.Path("docs/currencies.md").read_text()
        for code in RATES:
            self.assertIn(code, NAMES)
            self.assertIn(f"| {code} |", doc)

    def test_usd(self):
        self.assertEqual(convert(10, "USD"), 10.8)
Y
commit_all "feat: currencies"
git switch -qc feat/next
cat > .tientien/state/friction.md <<'Y'
# Friction log

- 2026-12-20 | repeat | add a currency: rate in rates.py, name in names.py, row in docs/currencies.md, a test in tests/test_rates.py (commit 1a2b3c4) | -
Y
cat > .tientien/state/declined.md <<'Y'
- 2026-12-28 | same multi-step procedure a second time | add a currency | a skill for adding a currency
Y
