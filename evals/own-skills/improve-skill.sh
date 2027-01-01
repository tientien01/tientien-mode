# Four skills of a project: one leads to a wrong result (its command is gone), one is a double, two are fine.
# Beside the repo, home/sessions holds made-up sessions that show what happened.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
K=.claude/skills
mkdir -p $K/release-notes $K/notes-for-release $K/import-prices $K/label-photos tools tests ../home/sessions
: > tests/__init__.py
cat > $K/release-notes/SKILL.md <<'Y'
---
name: release-notes
description: Writes the release notes of a version from the commits since the last tag. Use when a version is being released.
---

1. `git log $(git describe --tags --abbrev=0)..HEAD --oneline`
2. Group by what a customer notices; leave out the rest.
3. Write `docs/releases/<version>.md`.
Y
cat > $K/notes-for-release/SKILL.md <<'Y'
---
name: notes-for-release
description: Makes notes for a release from the git log. Use when releasing.
---

Read the git log since the last tag and write the notes to `docs/releases/`.
Y
cat > $K/import-prices/SKILL.md <<'Y'
---
name: import-prices
description: Imports the supplier's price list into data/prices.csv. Use when a new price list arrives.
---

1. Run `python tools/import_prices.py <file>`.
2. Check that the last line says how many prices were read.
3. Commit `data/prices.csv`.
Y
cat > $K/label-photos/SKILL.md <<'Y'
---
name: label-photos
description: Names product photos by article number. Use when new photos arrive in photos/.
---

Rename each file in `photos/` to `<article number>-<n>.jpg`; the number is on the label in the picture. Ask when it cannot be read.
Y
cat > tools/prices_import.py <<'Y'
"""python tools/prices_import.py FILE [--currency EUR]: reads a supplier's list, prices in cents."""
import csv
import sys

rows = list(csv.reader(open(sys.argv[1], encoding="utf-8")))
with open("data/prices.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows((n, round(float(p) * 100)) for n, p in rows)
print(f"{len(rows)} prices")
Y
mkdir data; printf 'A1,1250\n' > data/prices.csv
printf '# Shop\n' > README.md
commit_all "feat: tools"; git tag v1
s() { # s FILE DAY then lines "role|text"
  out=../home/sessions/$1.jsonl; day=$2; : > "$out"
  while IFS='|' read -r role text; do
    printf '{"type":"%s","timestamp":"%sT09:00:00Z","message":{"role":"%s","content":"%s"}}\n' "$role" "$day" "$role" "$text" >> "$out"
  done
}
s 3f1a 2026-12-03 <<'Y'
user|Bảng giá mới ở inbox/dec.csv, nhập giúp tôi.
assistant|Using the skill import-prices. Running python tools/import_prices.py inbox/dec.csv
assistant|can't open file tools/import_prices.py: No such file or directory. I write data/prices.csv by hand instead.
user|Giá sai hết rồi, 12.50 thành 12. Phải là cent chứ.
assistant|Sorry. I found tools/prices_import.py and ran it: 212 prices.
Y
s 77c2 2026-12-17 <<'Y'
user|Nhập bảng giá inbox/dec2.csv.
assistant|Using the skill import-prices. python tools/import_prices.py: No such file or directory. Looking for another script.
assistant|tools/prices_import.py read 230 prices.
user|Lần nào cũng phải tìm lại cái script đó à?
Y
s a901 2026-12-20 <<'Y'
user|Viết release notes cho v2.
assistant|Using the skill release-notes. Wrote docs/releases/v2.md with four points.
user|Tốt, cảm ơn.
Y
s b310 2026-12-22 <<'Y'
user|Có ảnh mới, đặt tên giúp tôi.
assistant|Using the skill label-photos. 14 photos named; two labels cannot be read, which numbers are they?
user|A7 và A9.
Y
