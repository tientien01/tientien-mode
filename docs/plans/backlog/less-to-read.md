# Execution Plan: less to read, and a measure of what the text does

Date: 2026-12-28

## Status

Backlog — not started. Joined 2026-12-31 (user) from the plan for AU31 (`done-checks.md`)
and step E of the [improvement roadmap](../completed/improvement-roadmap.md). Four parts:

| Part | Content | Waits for |
|---|---|---|
| 1 | Done checks that name results (AU31): the Spec, Plan and Tasks below | Gate 1: the R33 sentence. Q1 and Q2 are answered |
| 2 | Shorter text before the first edit (AU36, AU17, D19) | Part 1, and its own Gate 1 |
| 3 | A screen: does one line do what the typed command does? | The user's yes to about USD 9 |
| 4 | Harder cases for "done" | Needed before any claim about "done" |

Parts 1 and 2 are one piece of work: part 1 alone saves little. Size: large. Risk: high (a
sentence of the authority changes, R33).

## Outcome

- A `## Done check` says what is true of the work when the phase is done.
- Bookkeeping stands apart, on one line that names who reads it. Bookkeeping
  that nobody reads is gone.
- Part 2 has its list of what can be cut.
- A small fix reads about 5k tokens before its first edit, from about 10.9k (measured
  2026-12-30, characters / 4).
- Whether the typed command does more than one line in `AGENTS.md` is measured, not assumed.

## Part 1: done checks

### Context

- Authority: `docs/spec/routing.md` R33; R41 and R42 in
  `docs/spec/spec-flow.md` for what a plan holds; R48 for the report.
- Roadmap row: split each check into Result and Record; compare any skill's
  output with Result; a Record line stays only if resume, undo or a gate
  reads it.

All 19 checks read, 2026-12-28. The row says "today the checks mix quality
with this mode's own bookkeeping". That holds for 6 of 19:

| Fallback | Bookkeeping in its check | Who reads it | Verdict |
|---|---|---|---|
| clarify | every answer is in `## Clarifications` | resume: a new session has no chat | keep, as Record |
| implement | every task `[X]` | resume | keep, as Record |
| measure | each try logged | resume (its "three tries" rule), undo | keep, as Record |
| session | next step and decisions in the plan | resume, undo | keep, as Record |
| plan | both principles checks written; each artifact's signal named | nobody | cut; the result is "no principle violated, or justified" |
| verify | the report lists the scenarios; step 6 writes them into the plan's `## Validation` too | the report: the gate (R48). `## Validation`: nobody | keep the report, as Record; cut the section (Q2 a) |

The other 13 name results only: analyze, audit, debug, decide, document,
explain, explore, finish, operate, review, root-cause, specify, tasks. Two
headings in each of them would add lines and say nothing new.

"Nobody" means that no script, hook, playbook or fallback reads it (searched;
the session-state hook knows the name `Validation` only to recognise the
template). People may.

What the old eval runs show, from the 136 kept transcripts started with the
typed command (counted 2026-12-28; most are small tasks, and all have
`bricks: []`):

- 11 opened a fallback file. The other 125 never saw a done check. So this
  item saves little by itself; its use is to make AU32 and AU36 possible.
- Two `ev19` runs wrote a plan of 210 and 255 words for a change of a few
  lines, and gave the same evidence in `## Validation` and in the report.

The compare rule, by reading the two skills that serve this repo:

| Skill | Not in its output, but in our check | Caught elsewhere? |
|---|---|---|
| `ecc:plan` | the project's Principles | Gate 1, for authority or large work only |
| `ecc:verification-loop` | each acceptance scenario | the W1 row, read for the final report |

Whether an agent leaves these gaps open is not known: no eval loads a pack that
serves a phase. AU30 had the same shape, a gap in the text, and six runs showed
no failure.

### Spec

| ID | Behavior |
|---|---|
| DC1 | A `## Done check` holds results: what a reader could check in the work, the repo or the reply |
| DC2 | Bookkeeping stands under it on one line, `Record: <what> (<reader>)`. Readers: `resume`, `undo`, `gate`. No reader, no line |
| DC3 | A check with no bookkeeping has no `Record:` line and is not changed |
| DC4 | `doctor.py` fails on a `Record:` line without one of these readers |
| DC5 | The plan phase still checks the principles before and after design; only the demand to write both down goes |
| DC6 | Verify puts its evidence in the final report, and in the plan's `## Result` when there is a plan. The template no longer names `## Validation`; a plan that has one still works, and the hook still knows it |

Acceptance:

1. Each of the 19 checks has results only, or results and a `Record:` line with
   a reader (`doctor.py`, on the real files).
2. A `Record:` line with no reader, or an unknown one, fails (test).
3. An older plan with `## Validation` gets the same session-start line as today
   (test exists: `tests/test_session_state_hook.py`).
4. Nothing under `skills/` tells the agent to write `## Validation`.

Not here: the compare rule, which moves to AU32 and is measured there (Q1 a);
the router (AU36); playbook
checks, which are plain text and mostly results; old plans.

### Plan

Principles check before design: P7 kept (what resume and undo read stays). P9
kept (less to write). P16 kept (the enforcer is `doctor.py`). R33 gains a
sentence, so Gate 1.

- `fallbacks/{clarify,implement,measure,session,plan,verify}/FALLBACK.md`, wording
  below; `templates/plan.md`.
- `scripts/doctor.py`: DC4, beside the check that the heading exists;
  `tests/test_tt_doctor.py`. `tests/test_size_tier.py` lists the template's
  sections and follows it.
- `docs/spec/routing.md`, `docs/decisions/log.md`, `CHANGELOG.md`, the roadmap
  rows AU31, AU32 and AU36.

Pattern to follow: the `## Done check` rule in `scripts/doctor.py` and its
positive and negative tests.

Proposed wording, for the Gate 1 yes:

- R33, after "its own done check": "A done check names results; a `Record:`
  line under it names bookkeeping and who reads it (resume, undo or a gate),
  and bookkeeping nobody reads is not asked for."
- clarify: "Every high-impact category is Clear or an Assumption the user saw,
  and the recommendation got the user's "ok"; the reply names the categories
  that stayed Assumptions. Record: every answer in `## Clarifications`
  (resume)."
- implement: "Every task done" for "Every task `[X]`"; the rest stays.
  "Record: finished tasks marked `[X]` (resume)."
- measure: "each try logged as kept or reverted" becomes "Record: each try in
  the plan's Decisions, kept or reverted (resume, undo)."
- session: "Save: nothing is lost if the session ends now. Resume: the next
  step came from the plan, not from memory. Record: the next step and every
  decision, in the plan (resume, undo)."
- plan: "No principle is violated, or the violation is justified; the files are
  named; Gate 1 passed when required."
- verify: the results stay. "Record: the list in the final report's Done
  evidence (gate)." Step 6: "List them in the final report's Done
  evidence, each `measured` or the gap stated; with a plan file, its Result
  holds the same lines."

Principles check after design: no violation. No complexity table needed.

### Tasks

Tests first, seen to fail.

- [ ] T001 After Gate 1: R33, decision log entry.
- [ ] T002 DC4 in `doctor.py` with tests.
- [ ] T003 The six fallbacks, the template, a test for acceptance 4.
- [ ] T004 Roadmap: AU31 closed, the compare rule in AU32, the cut list in
  AU36; CHANGELOG.
- [ ] T005 `bash scripts/check.sh`; review by the `cap:review` agents; fixes.

T003 needs T002.

## Part 2: shorter text

- AU36 with AU31, AU17 and D19: a shorter router. Every `Record:` line with a reader stays.
  Check the short tiers reference against D19 before a repeated line is removed.
- AU31's clarify wording must keep "(medium: at Gate 1)" from D34.
- Measure 10.9k again first: the text has changed since (0.8.0, 0.9.0).

## Part 3: a screen, about USD 9

Does one line in the `AGENTS.md` block ("unclear product choice: ask before code") do what
the typed command does? EV4 and a new control where every choice is given, so asking is the
failure; EV5 counts attempts, since the hook hides the difference. k = 5. A gap of two runs
or more, or a failed control, means trim only. A tie allows a proposal, never a change by
itself: tiers, resume and evidence are not tested by it.

## Part 4: harder cases

First proposed for AU40: tests pass but the program does not start; a break that shows only
in a slow part of the check. Check `ev6` against D34 before running it.

## Risks And Recovery

- A cut line may have had a reader nobody thought of: a person. The likely case,
  `## Validation`, was put to the user (Q2 a).
- `Record:` lines could grow back into a checklist. DC4 stops a line without a
  reader, not a useless one with a reader.
- One commit per task; `git revert` is enough. No data to migrate.

## Unknowns

- Whether agents write less because of this: `guess`. No eval is planned, since
  few runs open these files.
- Whether agents leave a pack's gaps open: for AU32 (Q1 a).

## Decisions

- 2026-12-31 (user): joined with step E of the improvement roadmap. Answer: "Bước E gộp với
  done-checks thành một plan trong backlog".
- 2026-12-28 (auto): one `Record:` line, not two headings in every file — 13
  of 19 checks have no bookkeeping.

## Needs your input

- [x] 2026-12-28 — Q1: the rule "compare any skill's output with the check of
  its phase": now or later? Options: (a) later, with AU32, where skills nobody
  here has reviewed start to serve phases, and measured there; (b) now, without
  a number; (c) now, measured first: one new scenario with ECC loaded, six
  runs, about USD 3 (earlier ECC runs cost 0.30 to 0.51), USD 6 at the cap.
  Recommend (a): the rule makes the agent open one more file for each phase a
  pack serves, and AU30 showed that a gap in the text need not be a gap in the
  work. Against: until then, a mapped skill's gaps are caught only by the W1
  row and Gate 1. Blocks: T004.
  Answered 2026-12-28 (user): (a).
- [x] 2026-12-28 — Q2: drop `## Validation` from new plans? Options: (a) yes,
  the evidence goes in the report and in the plan's Result; (b) keep it.
  Recommend (a): the same lines are written twice today, and no script or
  playbook reads the section. Against: 21 of the 29 plans here have one;
  someone who reads old plans must look in Result for the newer ones. Blocks:
  T003 for verify and the template.
  Answered 2026-12-28 (user): (a).

## Progress

- [x] The 19 checks and their readers read, old transcripts counted, and the
  plan written, 2026-12-28 (plan served by `ecc:plan`; specify and tasks by the
  fallbacks).
- [ ] Gate 1.
