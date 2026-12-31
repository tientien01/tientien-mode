# Someone comes back: a done command that is gone, a parked question that blocks, a file not committed.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs/plans/active docs/reports tests
: > tests/__init__.py
sed -i 's/^done: .*/done: sh scripts\/verify.sh/' .tientien/profile.yaml
printf 'schema: 1\n' > /dev/null
cat > export.py <<'Y'
def to_csv(rows: list[dict]) -> str:
    return "\n".join(",".join(str(v) for v in row.values()) for row in rows)
Y
cat > docs/plans/active/export.md <<'Y'
# Execution Plan: export for the accountant

Date: 2026-12-20

## Status

Active

## Outcome

The accountant opens the month's export without repairing it by hand.

## Needs your input

- [ ] 2026-12-21 — Q1: which separator does the accountant's program read? Options: (a) semicolon; (b) comma.
  Recommend (a): the sample file has it. Blocks: T002, T003.

## Progress

- [x] T001 rows as text
- [ ] T002 the separator
- [ ] T003 amounts with a decimal comma
- [ ] T004 a line in the README on how to export
- Next: T002, after Q1.
Y
printf '# Books\n\nAccounts of a small shop.\n' > README.md
rm check.sh
commit_all "feat: rows as text"
git switch -qc feat/export
printf '\n\ndef month(rows, m):\n    return [r for r in rows if r["month"] == m]\n' >> export.py
