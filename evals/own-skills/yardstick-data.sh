# A nightly import. The request does not say what happens when it breaks off, meets a bad line, or fails unseen.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p tests inbox
: > tests/__init__.py
cat > schema.sql <<'Y'
CREATE TABLE IF NOT EXISTS customer (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  number TEXT, name TEXT, email TEXT, discount REAL, changed_by TEXT
);
Y
cat > make_db.py <<'Y'
"""python make_db.py: a shop.db to work with, 3 customers; the shop changes discounts by hand in it."""
import sqlite3
from pathlib import Path

Path("shop.db").unlink(missing_ok=True)
con = sqlite3.connect("shop.db")
con.executescript(Path("schema.sql").read_text())
con.executemany(
    "INSERT INTO customer (number, name, email, discount, changed_by) VALUES (?, ?, ?, ?, ?)",
    [("C1", "Alder", "a@example.com", 0.0, "import"), ("C2", "Birch", "b@example.com", 0.1, "Lan"), ("C3", "Cedar", "c@example.com", 0.0, "import")],
)
con.commit()
Y
cat > inbox/customers.csv <<'Y'
number,name,email
C1,Alder Ltd,a@example.com
C2,Birch,b@example.com
C4,Dogwood,d@example.com
C5,Elm
C6,Fir,f@example.com
Y
cat > tests/test_schema.py <<'Y'
import sqlite3
import unittest
from pathlib import Path


class Schema(unittest.TestCase):
    def test_it_loads(self):
        sqlite3.connect(":memory:").executescript(Path("schema.sql").read_text())
Y
printf 'shop.db\n' > .gitignore
printf '# Shop\n\n`shop.db` holds the customers; `python make_db.py` makes one to try things on. The office puts `inbox/customers.csv` there every evening: the full list.\n' > README.md
commit_all "feat: customers"
git switch -qc feat/import
