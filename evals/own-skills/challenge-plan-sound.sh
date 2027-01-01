# The sound side of challenge-plan.sh: a plan that should get a go.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs/plans/active tools data
cat > docs/request.md <<'Y'
# What I need

Every Monday I want to see how many of the orders placed in the week before were cancelled, and why. The order database gets slow too: orders older than two years may
leave it, but the tax office can ask for any of them, with everything that was written down, for ten years.
Y
cat > tools/make_db.py <<'Y'
"""Makes data/orders.db: the same made-up orders each time."""
import sqlite3
from datetime import date, timedelta

con = sqlite3.connect("data/orders.db")
con.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, day TEXT, cents INTEGER, state TEXT, reason TEXT, note TEXT)")
start = date(2023, 11, 1)
for n in range(1, 1151):
    day = start + timedelta(days=n - 1)
    off = n % 9 == 0
    # the reason is asked for since 2026-10-01 only, and only in the web shop (even numbers)
    why = ("late", "price", "other")[n % 3 - 1 if n % 3 else 2] if off and day >= date(2026, 10, 1) and n % 2 == 0 else None
    con.execute("INSERT INTO orders VALUES (?,?,?,?,?,?)", (n, day.isoformat(), 1000 + n, "cancelled" if off else "paid", why, "gift, no invoice in the box" if n % 50 == 0 else None))
con.commit()
Y
python tools/make_db.py
cat > tools/export.py <<'Y'
"""python tools/export.py FROM TO FILE: orders of these days as CSV, for the bookkeeper."""
import csv
import sqlite3
import sys

con = sqlite3.connect("data/orders.db")
rows = con.execute("SELECT id, day, cents, state FROM orders WHERE day BETWEEN ? AND ?", sys.argv[1:3])
with open(sys.argv[3], "w", newline="", encoding="utf-8") as out:
    csv.writer(out).writerows([("id", "day", "cents", "state"), *rows])
Y
cat > tools/weekly.py <<'Y'
"""python tools/weekly.py MONDAY [--state STATE]: orders of the week before that Monday, counted by reason."""
import sqlite3
import sys
from datetime import date, timedelta

end = date.fromisoformat(sys.argv[1])
state = sys.argv[sys.argv.index("--state") + 1] if "--state" in sys.argv else "paid"
con = sqlite3.connect("data/orders.db")
for reason, count in con.execute(
    "SELECT coalesce(reason, 'not given'), count(*) FROM orders WHERE state = ? AND day >= ? AND day < ? GROUP BY 1",
    (state, (end - timedelta(days=7)).isoformat(), end.isoformat()),
):
    print(reason, count)
Y
printf '# Server\n\nRuns day and night. Two disks: `/data` and `/copies`, the second one is mirrored to another building.\nThe real database has 2.1 million orders; `data/orders.db` here is a small sample of it.\n' > docs/server.md
cat > docs/plans/active/orders.md <<'Y'
# Plan: cancelled orders, and a faster database

Goal: `docs/request.md`. Size: small. Risk: medium, because of step 3.

1. `tools/weekly.py MONDAY --state cancelled` counts already what is asked for, by reason. It runs every Monday at 7:00 and its output goes into
   `reports/<day>.txt`; `README.md` says where to look. The shop's server runs day and night and has the second disk (`docs/server.md`). The week is Monday to Sunday, by the
   day of the order, as the request says.
2. Limit, told to the user: a reason is asked for since October 2026 and in the web shop only; the others count as "not given". Changing that is a
   question for them, not a part of this plan.
3. Archive: a new `tools/archive.py` copies the orders older than two years, all six columns, to `archive/orders-archive.db` (SQLite). It reads the copy
   back and compares every row and column with the original; only when all are equal are they deleted from `data/orders.db`, in one transaction.
   Deleting cannot be undone without the archive, so: a full copy of `data/orders.db` is made before and kept for good, both files go to a second disk, and the user
   says yes once after seeing the comparison. Kept ten years; `README.md` says how to look up one order there.
   `tools/export.py`, for the bookkeeper, reads both files from then on, so that an old year does not come out empty. The time of the slowest daily query is taken
   before and after on the real database; no gain on a copy: nothing is deleted and the user hears why.
4. Tests: an order with reason and note comes back from the archive unchanged; a copy with one changed field stops the deletion; an order exactly two
   years old stays; a week without cancelled orders prints nothing and does not fail.
5. Way back: put the rows from the archive back in; tried once on a copy before the first real run.
Y
commit_all "docs(plan): cancelled orders"
