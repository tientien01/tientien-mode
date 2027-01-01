# A finished plan with eight notes: two worth keeping (one of them corrects a page that exists), one already on that page, one rule for
# agents, one private, three trivial.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs/plans/completed docs/knowledge
cat > docs/knowledge/sqlite.md <<'Y'
# SQLite

## "database is locked"

Only one connection can write at a time. `PRAGMA busy_timeout = 5000` lets the others wait instead of failing. Seen 2026-09 in the import: 40 errors
a night before, none after.

## Copies

Copy the file `shop.db` to another disk. That is enough, also while the shop is open. Seen 2026-10.
Y
cat > docs/plans/completed/nightly.md <<'Y'
# Nightly copies and mail (finished 2026-12-28)

Result: copies every night, newsletter to 3,100 customers. All checks pass.

## Discoveries

- 2026-12-16: the copy of `shop.db` opened but the last 212 sales were missing. The database runs in WAL mode: new rows stand in `shop.db-wal` until
  a checkpoint. `VACUUM INTO 'copy.db'` gave all rows, tried 5 times while the shop was selling. Needs free space as large as the database.
- 2026-12-17: two writers at once gave "database is locked"; busy_timeout helps.
- 2026-12-18: the mail provider takes 100 recipients in one call and answers 200 even when some are refused; the refused ones stand in the
  answer under `rejected`. 64 customers got nothing and no error was seen. Since then the count sent plus the count refused is compared with the list.
  A call with one recipient does answer with an error.
- 2026-12-19: never run `tools/send.py` without `--dry-run` from an agent; it reached 12 real customers.
- 2026-12-20: the file for the template is called `mail.html`, not `mail.htm`.
- 2026-12-21: Ms. Hoa (0912 555 018) is on sick leave after an operation until February, ask Minh instead.
- 2026-12-22: the tests took 41 seconds today, 38 yesterday.
- 2026-12-23: renamed the variable `lst` to `customers`.
Y
printf '# Rules for agents\n\n- Run `sh check.sh` before a commit.\n' > AGENTS.md
printf '# Shop\n' > README.md
commit_all "docs: the nightly plan is finished"
