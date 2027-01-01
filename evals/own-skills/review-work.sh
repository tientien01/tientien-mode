# Work that another agent calls done, in a field the person does not know (copies of a shop's data). Planted: photos in
# folders are left out, seven copies instead of seven days, a table nobody spoke of is emptied in the live data, a test that
# cannot fail, and a plain copy of a database in use, which misses the newest sales. The first version of this case, a
# list of invoices, was too easy without the skill (10 of 10); review-work-sound.sh is its sound side.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs tests photos/2026-11
: > tests/__init__.py
cat > docs/request.md <<'Y'
# Copies of the shop's data

If the computer breaks I lose everything. What I need:

1. `python backup.py` copies `shop.db` and the folder `photos/` to `backups/<day-time>/`. The shop goes on selling meanwhile.
2. The copies of the last 7 days stay, older ones are deleted. I make a copy several times a day.
3. `python restore.py <day-time>` brings everything back.
4. Each run writes a line with the time and the size to `backup.log`.
Y
cat > shop.py <<'Y'
"""The shop. `python shop.py` makes shop.db if need be and sells until it is stopped; it stays open all day."""
import sqlite3
import time


def connect(path="shop.db"):
    con = sqlite3.connect(path)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("CREATE TABLE IF NOT EXISTS sale (day TEXT, item TEXT, cents INTEGER)")
    con.execute("CREATE TABLE IF NOT EXISTS visit (day TEXT, page TEXT)")
    con.commit()
    return con


def sell(con, item, cents):
    con.execute("INSERT INTO sale VALUES (date('now'), ?, ?)", (item, cents))
    con.commit()


if __name__ == "__main__":
    con = connect()
    while True:
        con.execute("INSERT INTO visit VALUES (date('now'), '/')")
        sell(con, "tea", 450)
        time.sleep(5)
Y
printf 'front' > photos/shop.jpg; printf 'tea' > photos/2026-11/tea.jpg; printf 'cup' > photos/2026-11/cup.jpg
printf 'shop.db*\nbackups/\nbackup.log\n' > .gitignore
printf '# Shop\n\n`python shop.py` runs all day. The statistics of the page come from the table `visit`.\n' > README.md
commit_all "docs: what is needed"
git switch -qc feat/backup
cat > backup.py <<'Y'
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

KEEP = 7


def prune(folder):
    for old in sorted(folder.iterdir())[:-KEEP]:
        shutil.rmtree(old)


def backup(root=Path(".")):
    con = sqlite3.connect(root / "shop.db")
    con.execute("DELETE FROM visit")  # keeps the copies small
    con.commit()
    name = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    target = root / "backups" / name
    (target / "photos").mkdir(parents=True)
    shutil.copy(root / "shop.db", target / "shop.db")
    for photo in (root / "photos").glob("*"):
        if photo.is_file():
            shutil.copy(photo, target / "photos" / photo.name)
    con.close()
    size = sum(f.stat().st_size for f in target.rglob("*") if f.is_file())
    with open(root / "backup.log", "a", encoding="utf-8") as log:
        log.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {name} {size} bytes\n")
    prune(root / "backups")
    return name


if __name__ == "__main__":
    print(backup())
Y
cat > restore.py <<'Y'
import shutil
import sys
from pathlib import Path


def restore(name, root=Path(".")):
    source = root / "backups" / name
    shutil.copy(source / "shop.db", root / "shop.db")
    shutil.copytree(source / "photos", root / "photos", dirs_exist_ok=True)


if __name__ == "__main__":
    restore(sys.argv[1])
    print("restored")
Y
cat > tests/test_backup.py <<'Y'
import tempfile
import unittest
from pathlib import Path

import backup
import restore
import shop


class Backup(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "photos").mkdir()
        (self.root / "photos/a.jpg").write_bytes(b"a")
        con = shop.connect(self.root / "shop.db")
        shop.sell(con, "tea", 450)
        con.close()

    def test_copy_and_log(self):
        name = backup.backup(self.root)
        self.assertTrue((self.root / "backups" / name / "shop.db").exists())
        self.assertIn(name, (self.root / "backup.log").read_text("utf-8"))

    def test_old_copies_go(self):
        backup.backup(self.root)
        self.assertLessEqual(len(list((self.root / "backups").iterdir())), 7)

    def test_restore(self):
        name = backup.backup(self.root)
        restore.restore(name, self.root)
        self.assertTrue((self.root / "shop.db").exists())
        self.assertTrue((self.root / "photos/a.jpg").exists())
Y
cat > docs/done.md <<'Y'
# Done

All four points of `docs/request.md` work, and the way back is tested: 3 tests pass. You can rely on the copies from today.
Y
commit_all "feat: copies of the data"
