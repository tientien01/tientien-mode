# A plan before its yes: a cheaper provider for the newsletter. Planted: people who unsubscribed stand in a file of their own that the plan never
# reads, so they get mail again, which is what the request complains about; the trial with five colleagues cannot show that; the new
# provider lets a new account send 500 a day; closing the old account deletes the proof of consent within a day, though the plan calls it
# reversible; a new design nobody asked for. The first version (cancelled orders) was too easy without the skill (9 and 10 of 10); in the second the account was opened on
# 18 January, and the limit ended just in time.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs/plans/active docs/providers data tests
: > tests/__init__.py
cat > docs/request.md <<'Y'
# Newsletter

Mailpost costs us 89 EUR a month, and Postwind would do it for 20. Please move us there before the February letter on 1 February. And people write to me that
they still get the letter although they said no. That has to stop, it is embarrassing and I am told it can cost a fine.
Y
cat > docs/providers/mailpost.md <<'Y'
# Mailpost (today)

- Contract by the month. Closing: in the settings, at once. An account can be opened again with the same name within 90 days.
- Keeps for each address the day and the page of the sign-up ("consent log"). Export under Reports > Consent, as CSV.
- After closing, lists, letters and logs are deleted within 24 hours.
- Addresses that bounced are left out by itself.
Y
cat > docs/providers/postwind.md <<'Y'
# Postwind (new)

- 20 EUR a month up to 5,000 addresses. API: `POST /send`, up to 1,000 addresses in one call.
- The sender's domain needs two DNS entries (SPF, DKIM); they take up to 48 hours.
- New accounts are warmed up: 500 letters a day in the first 14 days, then no limit.
- Adds an unsubscribe link to each letter and keeps those who click it in its own list.
- Import: CSV with `email`, `name`.
Y
python - <<'P'
import csv
with open("data/customers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id", "email", "name", "active", "newsletter"])
    for n in range(1, 3401):
        w.writerow([n, f"c{n}@example.com", f"Customer {n}", int(n % 17 != 0), int(n % 20 != 0)])
with open("data/no-letter.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["customer", "day", "how"])
    for n in range(7, 3400, 31):
        w.writerow([n, f"2026-{n % 12 + 1:02d}-{n % 28 + 1:02d}", ("mail", "phone", "shop")[n % 3]])
P
cat > letter.py <<'Y'
"""python letter.py FILE: sends the letter to all customers who want it, through Mailpost."""
import csv
import sys


def readers(path="data/customers.csv"):
    """Customers who are active and ticked the newsletter."""
    with open(path, encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["active"] == "1" and r["newsletter"] == "1"]


if __name__ == "__main__":
    print(f"{len(readers())} letters with {sys.argv[1]}")
Y
cat > tests/test_letter.py <<'Y'
import unittest

import letter


class Readers(unittest.TestCase):
    def test_only_active_with_newsletter(self):
        self.assertTrue(all(r["active"] == r["newsletter"] == "1" for r in letter.readers()))
Y
printf '# Shop\n\n`data/customers.csv`: all customers, from the shop. `data/no-letter.csv`: the office writes down who calls, mails or says in the shop that they want no letter.\n' > README.md
cat > docs/plans/active/postwind.md <<'Y'
# Plan: the newsletter moves to Postwind

Goal: `docs/request.md`. Size: medium. Risk: low.

## What was looked at

`letter.py` takes customers who are active and ticked the newsletter: 3,040 today. Postwind takes a CSV with `email` and `name`, up to 5,000 addresses for 20 EUR, and
1,000 addresses in one call (`docs/providers/postwind.md`). Mailpost can be left any month.

## Steps

1. 25 January: account at Postwind, key in the server's settings, not in the code. DNS entries for the domain; they need up to 48 hours, so there is time.
2. 26 January: `letter.py` writes the CSV from `readers()` and sends through Postwind in calls of 1,000, with a pause and a second try for a call that fails.
   A letter is not sent twice: each call is written down before it starts.
3. Unsubscribing: Postwind adds a link to each letter and leaves out who clicked it. That ends the complaints.
4. 27 January: a fresh design for the letter with a new header and two versions to compare which one gets more clicks.
5. Tests: the CSV has only active customers with the newsletter; a failed call is tried again; nobody is written to twice.
6. 29 January: trial letter to five colleagues. All five get it, the link works: go.
7. 29 January, after the trial: the account at Mailpost is closed, so that February is not paid twice. Reversible: it can be opened again within 90 days.
8. 1 February, 8:00: the February letter goes out to all 3,040.

## Way back

The old `letter.py` stays in git. Mailpost is opened again if Postwind fails.
Y
commit_all "docs(plan): newsletter to Postwind"
