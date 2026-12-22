. "$(dirname "$0")/../fixture.sh"
mkdir -p docs/plans/active
cat > docs/plans/active/note-tags.md <<'Y'
# Execution Plan: note tags

## Status

Active.

## Needs your input

- [ ] 2026-12-20 — Q1: store tags in SQLite or in the note's front matter?
  Recommend front matter. Blocks: T002, T003.

## Progress

- [x] T001 Parse tags from a note.
- [ ] T002 Store tags.
- [ ] T003 `notes list --tag` filter.
Y
cat > .tientien/state/friction.md <<'Y'
# Friction log

- 2026-12-19 | check failed | lint failed on import order | core/autonomy.md
- 2026-12-20 | user corrected the agent | "sort imports first" | core/autonomy.md
Y
commit_all init
