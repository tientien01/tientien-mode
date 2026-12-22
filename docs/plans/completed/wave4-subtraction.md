# Execution Plan: wave 4 — subtract (AU20–AU23, profile PV1, PV5, PV7)

Date: 2026-12-22

## Status

Completed 2026-12-22 (Result below). Opened 2026-12-22 (user: "mở bước 9
wave 4"), roadmap priority step 9. Gate 1 passed the same day: it moves text out of `SPEC.md` and
changes where some rules live, so the authority changes and the user
approves first (`core/autonomy.md`). Size: large (authority file, about
25 files). Branch `feat/wave4-subtraction`. No code is written before
the yes.

## Outcome

Less to read, nothing lost: a reader of this repo meets each rule once,
in one place, with one ID.

- `SPEC.md` falls from 827 lines (57 KB, measured 2026-12-22) to an
  index of about 250 lines (inferred from the section sizes below);
  every requirement ID still resolves to one file.
- No table is written twice: where a runtime file and `SPEC.md` both
  hold a table, one owns it and the other links to it; a test fails on
  a second copy.
- No ID means two things: active plan items carry their plan's prefix.
- Session start and "what next?" list only plans someone works on.
- The profile template carries no line a user's project never reads.

Nothing in this plan changes what the plugin does for a user's project,
except PV1 and PV5 (template and `roles`), which keep old profiles valid.

## Context

Measured 2026-12-22 on `main` at 270d0bd unless labelled.

- `SPEC.md` 827 lines. Sections: §6 requirements, lines 139–651 (513
  lines, 62 %); §7.1–7.5 acceptance lists for shipped versions, lines
  674–792 (119 lines); 13 version tags (`v0.2`, `v0.3` …) inside §6.
  R51 step 4 (already in `SPEC.md`, user 2026-12-10) says: past about
  400 lines, §6 splits by area into `docs/spec/<area>.md`; steps 1–3
  were done 2026-12-10, step 4 never ran.
- AU20, drift found: the work-type table is in `SPEC.md` R47 and in
  `skills/tientien-mode/references/work-types.md`; the Gate column
  already differs on three rows:

  | Type | `SPEC.md` R47 | `work-types.md` (what the agent reads) |
  |---|---|---|
  | W1 | R6, R8 | Gate 1 by size, Gate 2 |
  | W6 | Authority files: R22 | authority files: Gate 1 |
  | W8 | R6 | Gate 2 |

  W1 and W8 say the same in other words (R6 = gates, R8 = commit rule);
  W6 differs in meaning (R22 is the explain brief, not Gate 1).

  The situation table S1–S21 is also in both (`SPEC.md` §2 and
  `work-types.md`, 21 rows each); its wording differs, not its
  meaning (not checked row by row yet).
- AU22, colliding IDs: `SPEC.md` uses P1–P20 (principles), D1–D19
  (defects), C1–C10 (v0.4 acceptance); active plans reuse them for
  other things: `profile-v2.md` P1–P7, `docs-scaffold-v2.md` D1–D5,
  `catalog-v2.md` C1–C12; `harness-improvement-v2.md` H1–H8 against
  completed `v0.4.1-superpowers-start.md` H. Task IDs `T001` are per
  plan and stay.
- AU23: the session-state hook reads only the profile's `plans` folder
  (`hooks/scripts/tt_hook.sh:203-216`), and `playbooks/next.md` reads the
  same folder, so a sibling `docs/plans/backlog/` is unread by both with
  no code change. Not started today: `docs-scaffold-v2.md`,
  `harness-improvement-v2.md`; blocked outside the repo:
  `codex-acceptance.md` (13 open steps shown at every session start).
  `docs/design.md` (529 lines, "history only") is named in `AGENTS.md:21`,
  `README.md:92`, `SPEC.md:5`, `SPEC.md:634`.
- Who reads `SPEC.md` by code: `tests/test_doc_links.py`,
  `tests/test_glossary.py` (bold terms of sections 2–6),
  `tests/test_spec_enforced.py` (section 3), `tests/test_size_tier.py`
  (R30), `tests/test_tt_scaffold.py`. The plugin never reads it at run
  time (R51 text), so the split costs users nothing.
- Profile (from `profile-v2.md`, rechecked): `project_terms` is line 42
  of `templates/profile.yaml` and read only by `scripts/doctor.py:472`
  (dev tooling of this repo); this repo's profile lacks `specs` and
  `stack`, which the template has; `gen_roles.sh` `runtime` prints
  nothing for a role missing from `roles`, so the host default runs, not
  `lead`'s runtime.
- Prior art: OpenSpec keeps current specs per capability and archives a
  finished change (named in the roadmap 2026-12-19; not yet in
  `docs/research/prior-art.md`: T001 reads the source and adds the note
  with date and commit).

## Spec

What changes, item by item. Each item lands as its own commit.

- **AU23 — backlog folder.**
  - New folder `docs/plans/backlog/` with a short `README.md`: plans
    nobody works on; moving one back to `active/` opens it.
  - Move there: `docs-scaffold-v2.md`, `harness-improvement-v2.md`, and
    `codex-acceptance.md` if Q2 says so. `profile-v2.md` moves there at
    the end of this plan with PV2–PV4, PV6 still open.
  - Delete `docs/design.md` (git keeps it); the four lines that name it
    point to git history or are removed.
  - The roadmap's priority list names the new paths.
- **AU21a — history out of `SPEC.md`.**
  - §7.1–7.5 (acceptance of shipped versions) move into the matching
    completed plan (`v0.2-onboarding.md`, `v0.3-spec-flow.md`,
    `v0.4-engines-learning.md`, `v0.4.2-friction-capture.md`,
    `v0.5-evals.md`) under `## Acceptance`; the §7 table keeps one link
    per version.
  - Version tags inside §6 are removed (`(v0.2 focus)`, "is v0.3" in the
    R49 table): the milestone table already says when each landed.
  - IDs (A1, B3, C10, F1, V1 …) do not change.
- **AU20 — one owner per table.** Per Q1. With (a): `work-types.md`
  owns the work-type table and the situation table; `SPEC.md` R47 and
  §2 keep each ID with one sentence and a link, and say that file is
  authority for that table. The three drifted Gate cells are settled
  first (Q3), then the copy is removed. A test fails when `SPEC.md`
  holds a row `| W<n> ` or `| S<n> ` again.
- **AU21b — R51 step 4, if still past about 400 lines.** §6 splits by
  area into `docs/spec/<area>.md` (as R51 names them: `routing.md`,
  `onboarding.md`, `spec-flow.md`, `work-types.md`, `hosts.md`, plus
  one for autonomy and hooks if the cut needs it). `SPEC.md` keeps
  purpose, users, principles, scope, milestones, and a table
  `| IDs | File |`. The profile's `authority` lists `SPEC.md` and
  `docs/spec/`; `AGENTS.md` says the same. Tests that read §6 read the
  new files.
- **AU22 — prefixed IDs in active and backlog plans.** `catalog-v2.md`
  C → CV, `docs-scaffold-v2.md` D → DS, `profile-v2.md` P → PV,
  `harness-improvement-v2.md` H → HI; every reference to them (roadmap,
  other plans) is renamed in the same commit. Completed plans stay as
  they are (history). S1–S21: Q-C of the roadmap, asked after AU20
  lands.
- **PV1 — `project_terms` leaves the template**; stays in this repo's
  profile, where `doctor.py` reads it. `tt_check.sh` passes with and
  without it.
- **PV7 — this repo's profile gets `specs` and `stack`** as the template
  has them.
- **PV5 — short `roles`.** A role missing from `roles` runs as `lead`
  (`gen_roles.sh runtime` falls back to `lead`'s entry); the template
  shows `lead` and one commented example; the long form stays valid;
  `references/agents.md` says so in one line.

Not in this plan: PV2–PV4 and PV6 of `profile-v2.md` (after the evals),
any new rule, a release.

## Plan

- Principles check before design: P16 (docs describe the product as it
  is now; history in git and completed plans) is what AU21a and AU23
  apply. P7 (one source of truth) is what AU20 applies. R51 step 4 is an
  existing requirement, not a new one. R37 kept: no schema bump (PV1
  removes an optional line, PV5 accepts a shorter form). R40 kept:
  moved text keeps its no-engine, no-host rule where it applies.
- Order: lowest risk and most noise removed first (AU23), then history
  out (AU21a), then the drift fix (AU20), then the split (AU21b) on the
  smaller file, then IDs (AU22), then the profile items.
- After each SPEC step: count lines, run `bash scripts/check.sh`.

## Tasks

- [x] T001 Gate 1 (passed 2026-12-22); prior-art note on OpenSpec specs and
  archive, read from source, date and commit.
- [x] T002 AU23: backlog folder and README, moves, `docs/design.md`
  removed, four references fixed, roadmap paths; check.
- [x] T003 AU21a: §7.1–7.5 into the completed plans, version tags out;
  decision log entry; line count before and after; check.
- [x] T004 AU20: test first (fails today: a `| W1 ` row in `SPEC.md`),
  Gate cells per Q3, tables replaced by ID, sentence, link; decision
  log entry; check.
- [x] T005 AU21b: split §6 if `SPEC.md` is still past about 400 lines;
  ID → file table; tests that read §6 follow the text; profile
  `authority`, `AGENTS.md` and README lines; check.
- [x] T006 AU22: prefixes in active and backlog plans and their
  references; ask Q-C (S1–S21); check.
- [x] T007 PV1, PV7: template, this repo's profile, `tt_check.sh` test
  both ways; check.
- [x] T008 PV5: tests first (missing role → `lead`'s runtime; long form
  unchanged), `gen_roles.sh`, template, `agents.md` line; check.
- [x] T009 `GLOSSARY.md` line for backlog; CHANGELOG; roadmap Progress
  ticks AU20–AU23; `profile-v2.md` to backlog with what is left; Result.

## Risks And Recovery

- A link or section reference breaks after a move:
  `tests/test_doc_links.py` fails; fix in the same commit.
- A test that reads `SPEC.md` silently checks less after the split (the
  glossary test finds no bold terms in a now-empty §6): each moved
  reader asserts it found at least as many items as before (count
  recorded in T005).
- A rule is lost in the move: T005 diffs every `R<n>` and `P<n>` ID
  before and after; the set must be equal.
- An agent in a later session still reads `SPEC.md` alone and misses
  `docs/spec/`: the ID → file table sits at the top of §6's old place,
  and `AGENTS.md` names both.
- Each task is one commit: `git revert` of that commit undoes it.

## Unknowns

- U1: does the split land under 400 lines with R51's five areas, or does
  autonomy and hooks need a sixth file? Measured in T005.
- U2: do the S1–S21 rows differ in meaning between the two files?
  Checked row by row in T004 before one copy goes.

## Decisions

- 2026-12-22 (auto): the backlog is a sibling folder, not a status in
  the plan file — the hook and `next.md` already read only `plans`, so
  no code changes and the rule needs no new text (reversible: move the
  files back).
- 2026-12-22 (auto): completed plans keep their old IDs — they are
  history (P16) and renaming them buys nothing.

## Needs your input

- [x] 2026-12-22 — Q1: who owns a table written in both `SPEC.md` and a
  runtime file (work types, situations)? Options: (a) the runtime file
  owns it; `SPEC.md` keeps the ID, one sentence, a link, and names that
  file as authority for it (AU20 as written); (b) `SPEC.md` keeps the
  table and a test fails when the runtime copy differs (two copies stay,
  drift is caught). Recommend (a): the agent reads the runtime file, so
  that is where a fix lands; (b) keeps two edits per change. Blocks:
  T004.
  Answered 2026-12-22 (user): (a) the runtime file owns the table.
- [x] 2026-12-22 — Q2: move `codex-acceptance.md` to the backlog?
  Options: (a) yes, until the Codex subscription exists; it stops
  showing 13 open steps at every session start; (b) keep it active as
  "Blocked". Recommend (a): blocked outside the repo is the same as not
  started for anyone reading the list. Blocks: T002.
  Answered 2026-12-22 (user): (a) move it to the backlog.
- [x] 2026-12-22 — Q3: the three drifted Gate cells (W1, W6, W8): which
  wording is right? W1 and W8 mean the same in both (R6 is the
  autonomy gates, R8 the commit rule = Gate 2). W6 does not: R22 is the
  explain brief before shipping an authority-touching diff, while the
  runtime says Gate 1 (plan approval) — two different stops. Options:
  (a) runtime wording for W1 and W8; W6 names both stops ("authority
  files: Gate 1, then the R22 explain brief before shipping"); (b) the
  SPEC wording everywhere, runtime fixed to match; (c) runtime wording
  everywhere, R22 dropped from W6. Recommend (a): it loses neither
  stop; (c) silently drops the explain brief from documentation work.
  Blocks: T004.
  Answered 2026-12-22 (user): (a) runtime wording for W1 and W8; W6
  names Gate 1 and the R22 explain brief.

## Progress

- [x] Gate 1 passed 2026-12-22 (user: "duyệt plan, chọn theo khuyến nghị"): Q1–Q3 (a).
- [x] T002 AU23 (427be60): session-state lists 6 plans, was 9 (measured).
- [x] T003 AU21a: `SPEC.md` 827 → 712 lines (measured); 35 acceptance
  items moved (A 7, B 9, C 10, F 5, V 4), ids unchanged; 0 version tags
  left in §6 (13 before).
- [x] T004 AU20: `tests/test_table_owner.py` failed first (2 of 5), passes
  now; `SPEC.md` 712 → 690 lines; S1–S21 checked row by row: same meaning,
  SPEC-only details (situation names, "review" in W5, "fixes go through
  W1", W1's change/preserving flag) moved into `work-types.md`; W6 gate
  names Gate 1 and the explain brief (Q3 (a)).
- [x] T005 AU21b: `SPEC.md` 688 → 204 lines (measured); 7 files in
  `docs/spec/` (743 lines); R-id set (55) and P-id set (20) equal before
  and after; glossary reader finds the same 42 bold phrases and 17 terms;
  `tests/test_spec_split.py` guards the index and the ids. U1: seven
  areas, not five.
- [x] T006 AU22: 168 ids renamed in four plans (CV 78, DS 30, PV 27, HI 33) and 28
  references in the roadmap; SPEC principles P7, P13 left as they are;
  completed plans unchanged. Q-C (S1–S21) asked after this step.
- [x] T007 PV1, PV7: two tests failed first (`project_terms` in the
  template; `specs`, `stack` missing here), pass now. `stack: [python]` is
  what init writes for `pyproject.toml`; effect: `ecc:python-reviewer`
  now matches the review phase in this repo (catalog line 206).
- [x] T008 PV5: `test_a_role_left_out_runs_as_lead` failed first, passes
  now; the long form keeps its own runtime (test); template `roles` is
  `lead` plus one commented example. U2 of `profile-v2.md` (should
  `roles` be personal): not touched, it belongs to PV2.
- [x] T009: glossary line for backlog (with T002), CHANGELOG, roadmap
  AU20–AU23 and step 9 ticked, `profile-v2.md` in the backlog with PV2–PV4
  and PV6 open.

## Validation

- Done command: `bash scripts/check.sh` exit 0 after every commit; last
  run 418 passed (measured, local; not a CI run).
- Outcome, each line measured on this branch:
  - `SPEC.md` 827 → 204 lines; section 6 in seven `docs/spec/` files;
    R1–R55 and P1–P20 the same sets before and after
    (`tests/test_spec_split.py`).
  - No table twice: `tests/test_table_owner.py` fails on a W or S row
    outside `references/work-types.md`; its negative proof passes.
  - Prefixed ids: no active or backlog plan uses a bare C, D, P or H
    item id for its own items.
  - Session start lists 4 plans (was 9), this plan moved out: measured
    with `tt_hook.sh session-state` after the move.
  - Template without `project_terms`; this repo's profile has every
    template key; a role left out runs as `lead` (tests).

## Result

Wave 4 landed in eight commits on `feat/wave4-subtraction` (29069f1 …
a82317e plus this close). What a developer of this repo reads first fell
from an 827-line `SPEC.md` to a 204-line index; the requirements are the
same text in area files. Limits: the plugin's runtime read cost is
unchanged (it never read `SPEC.md`; inferred from R51's text, not
measured here); S1–S21 ids wait for Q-C; three completed plans keep
the old colliding ids as history. Follow-up: Q-C; roadmap step 10.
