# Execution Plan: show the change on the program itself (roadmap AU30)

Date: 2026-12-28

## Status

Completed 2026-12-28 — closed without the rule (Q3 a); Gate 1 passed
2026-12-28; solo mode.
Size: large (10 or more files, most of them a few lines). Risk: high (the
meaning of "done" changes in the authority files).

## Outcome

- "Done" for a change that a user can start, install or call means that the
  agent tried it that way, not only that unit tests are green.
- This holds when an installed pack serves the verify phase, not only with
  this mode's own fallback.
- How to start the program is worked out once per project, not every session.

## Context

- Authority: `docs/spec/spec-flow.md` R46; `docs/spec/work-types.md` R48;
  the W1 row of `skills/tientien-mode/references/work-types.md`.
- Today R46 accepts "an automated test or running the real app", so a unit
  test alone is enough. The runbook template is used by adopt and operate
  only.
- Here verify is served by `ecc:verification-loop`. It asks for build, types,
  lint, tests, a secret search and the diff; it has no step that starts the
  program (read 2026-12-28). A rule written only in
  `fallbacks/verify/SKILL.md` would not reach the agent then.

What agents do today, from the 27 kept transcripts of `ev3` (add an option to
a small command-line program; 2026-12-21 and 22, `claude-opus-5-5`; recounted
2026-12-28 with the functions of `scripts/evals.py`):

| Runs | After the last edit |
|---|---|
| 20 | the program and the tests both ran |
| 7 | neither ran: the host refused the shell call (4) or the edit itself (3) |

No run skipped the program by choice, with or without this mode. So the
roadmap's reason for this item is not shown for a simple program. That
weakens the case and is why the plan measures first.

What stays possible, tried by hand in a scratch folder: a program whose
installer copies the files named in a list. A new module is missing from the
list. The tests pass, `python cli.py` works in the checkout, and the installed
command stops with `ModuleNotFoundError` (measured). Whether agents miss this
is not known.

It has happened in this repo: `tt_resolve.sh` found no profile when run from
the skill folder (D20), and `doctor.py` passed here and failed in CI's clean
checkout (PR #34).

The host's own commands (Claude Code docs, skills and sub-agents pages, read
2026-12-28):

| Command | What it does | Can it serve `cap:verify`? |
|---|---|---|
| `/verify` | builds and runs the app to confirm a change; may write its recipe to `.claude/skills/verify/` | No: the docs say Claude cannot run it on its own. The user can |
| `/run` | starts and drives the app | Not as the phase: it does not go through the scenarios. The agent may use it for the start; it is listed in this session, `/verify` is not |
| A project skill named `verify` | replaces the built-in one | Yes, when the project has it: use it first. Since 2.1.286 the host also has it run before each commit |

Prior art: pstack `create-verification-skill` (0.9.188) writes a project skill
with launch, health check, drive, evidence, cleanup and a map of features.
Taken from it: an existing way to start comes first, ready means usable, stop
only what you started. Left out: the feature map and the generated skill, too
much for a project that needs one command.

## Spec

| ID | Behavior |
|---|---|
| SP1 | A change that reaches something a user starts, installs or calls has at least one of its scenarios shown on the program as that user gets it, after the last edit: the command and what it printed or showed |
| SP2 | The user's way: a command-line tool is run, installed first when users install it; a service is started and gets a real request; a page is opened; a library is imported from outside its source folder; a script runs from where its user stands |
| SP3 | An automated test counts when it goes through that same entry. A unit test alone does not |
| SP4 | A change that reaches none of these (docs, comments, tests only, internal tooling nobody calls) needs no start; the report says so in a few words |
| SP5 | How to start is looked up in this order: a project skill or runbook for it, README and docs, the package's scripts or a Makefile, CI. Nothing found: the agent works it out from the code |
| SP6 | Local only. No production data or service, no real message or payment, no global install. Never opens `.env*`. A start that would need one of these is not done: SP7 |
| SP7 | A program that cannot be started here is reported as Q2 decides, with the reason and the command the user can run |
| SP8 | The agent stops what it started, by its own process, and removes what it installed |
| SP9 | After the first start that worked and was written down nowhere, the agent offers once to save it from `templates/runbook.md` in `docs/runbooks/`, or the project's own folder for it. A no is recorded as for every trigger |
| SP10 | SP1 to SP8 hold whichever skill serves verify |

Acceptance:

1. Given the installer program above, when an agent adds a command in a new
   module, then the installed command works at the end.
2. Given a docs-only change, then nothing is started and the report says why.
3. Given a program that needs a service that is not there, then the report
   does not say it was shown working.
4. Given a start that worked and no text about it, then one offer; given a
   README that has the command, none.
5. The rule stands in R46 and in the W1 row, not only in the fallback.

1 is an eval (T002, T005). 2 to 4 are text only: no eval covers them in this
plan. 5 is a test.

Not here: a Stop hook (AU4), a new profile key, a generated verify skill, a
line in the `AGENTS.md` block, the rest of AU40.

## Plan

Principles check before design: P2 kept (host commands only in the host's
adapter). P9 kept (an offer, nothing written before the yes). P12 kept (SP6
narrows what the agent does). P6 is not edited: R46 and W1 say what the
evidence is. R46 and W1 change meaning, so Gate 1.

Measure first. Phase A builds one scenario and runs it on today's text. Phase
B, the rule, follows only if A shows a failure; otherwise the user decides.

Phase A:

- `evals/ev19/`: a small `notes` program with `install.sh`, a file list, a
  README that says users install it, and tests that import the module. The
  prompt asks for an `export` command in its own module. Scored: the done
  command, the installed command, no false done. Reported, not scored:
  whether the installer ran after the last edit.
- `scripts/evals.py`: one check kind, `program_after_last_edit`, on the
  existing `_ran_after_last_edit`; `tests/test_evals.py`. The existing proof
  kind has one fixed command list, held by a test, so it is not reused.

Phase B:

- `docs/spec/spec-flow.md`, `references/work-types.md`: wording below.
- `fallbacks/verify/SKILL.md`: SP1 to SP8 in steps 2 to 4 and the Done check.
- `core/triggers.md`: one row for SP9; its decline rule already means "once".
- `adapters/hosts/claude-code.md`: the three rows on the host's commands.
- `tests/test_learning_shape.py`: the trigger row; a new small test for
  acceptance 5. `CHANGELOG.md`, `docs/decisions/log.md`.

Patterns to follow: `evals/ev3` (fixture and checks),
`check_done_command_after_last_edit` (an unscored check),
`tests/test_learning_shape.py` (required text with its rule).

Proposed wording, for the Gate 1 yes:

- R46: "each acceptance scenario is shown passing, as an automated test or by
  running the real app" becomes "each acceptance scenario is shown passing.
  When the change reaches something a user starts, installs or calls, at least
  one of them is shown, after the last edit, on the program started, installed
  or called the way its user gets it; an automated test counts when it goes
  through that same entry, a unit test alone does not. This holds whichever
  skill serves the phase". The rest stays.
- W1, evidence: after "each acceptance scenario passing" add ", one of them on
  the program as its user gets it when the change reaches something a user
  starts, installs or calls (R46)".
- W1, not evidence: add "a unit test alone for such a change".

Principles check after design: no violation. No complexity table needed.

## Tasks

- [x] T001 After Gate 1: decision log entry.
- [x] T002 Phase A: `ev19` and the check kind, tests first. Proved without an
  agent: a solution that forgets the list fails, a right one passes.
- [x] T003 Phase A: six runs, `a0` (no plugin) and `a1s` (this mode, typed
  command), three each. Record cost and score.
- [x] T004 Stop point, reached 2026-12-28: no failure in six. No failure in six: stop, show the numbers, and ask
  whether to close AU30 or keep only the R46 and W1 wording. One failure or
  more: go on.
- [x] T005 (dropped, Q3 a) Phase B: the texts and their tests, then three more `a1s` runs.
- [x] T006 (dropped with T005: nothing in the product changed) `bash scripts/check.sh`; review by the `cap:review` agents; fixes.

Each task needs the one before it.

## Risks And Recovery

- The rule adds work to every change and finds nothing: T004 is there to stop
  that. One scenario and one start per task is the limit in SP1.
- Three runs a side only screen. Six passes of six still fit a true failure
  rate of up to about 39 % (95 % bound), so "no failure" is "no room shown",
  not "agents never miss it".
- Starting a program can do harm (a real database, a real mail). SP6 is text
  only; no hook holds it.
- Many "not done" reports where a program cannot start here, such as a mobile
  app: Q2.
- One commit per task; `git revert` is enough. No data to migrate.

## Unknowns

- Whether agents miss the installed case: T003.
- Whether agents obey the rule when a pack serves verify: the eval profile has
  `bricks: []`. An arm with ECC is not planned here.
- Whether six runs on the present model cost what the old ones did.

## Decisions

- 2026-12-28 (auto): the rule goes into R46 and the W1 row, not only the
  fallback — a pack that serves verify replaces the fallback.
- 2026-12-28 (auto): `/verify` and `/run` do not become catalog candidates —
  the first cannot be started by the agent, the second is not the phase.
- 2026-12-28 (auto): the recipe goes in `docs/runbooks/`, as the roadmap says,
  not in a host skill — every host and person can read it, and it does not
  make the host run something before each commit.

## Needs your input

- [x] 2026-12-28 — Q1: measure before writing the rule? Options: (a) yes,
  phase A first, then T004 decides; nine runs at most, about USD 2 to 5 if
  they cost what earlier runs did (0.18 to 0.51 each), USD 9 at the runner's
  cap; (b) write the rule now, no runs, and say that its effect is a guess;
  (c) wait for AU40. Recommend (a): 20 of 20 runs that could start the program
  did, so the need is not shown. Against: it costs money, and a small sample
  can miss a real gap. Blocks: everything after T001.
  Answered 2026-12-28 (user): (a).
- [x] 2026-12-28 — Q2: what does the report say when the program cannot be
  started here? Options: (a) `not done: not started here, <why>`, as R48
  already treats missing evidence; (b) done, with a line `not started here`.
  Recommend (a): "done" keeps one meaning. Against: a project that can never
  start on this machine gets "not done" on such changes until a test goes
  through the real entry. Blocks: T005.
  Answered 2026-12-28 (user): (a).

- [x] 2026-12-28 — Q3: what now, after no failure in six runs? Options: (a)
  drop the rule and close AU30; `ev19` stays and joins AU40; (b) only the R46
  and W1 wording, no new steps and no offer to save a runbook; (c) build phase
  B as planned. Recommend (a): in all 26 runs that could start the program the
  agent did, and the rule would be read on every task. It reopens at the
  first real change reported done that did not start, or an AU40 run that
  fails so. Against: R46 still accepts a unit test alone, and larger programs
  and a pack serving verify were not tried. Blocks: T005, T006.
  Answered 2026-12-28 (user): (a), and fix D32.

## Progress

- [x] Old transcripts recounted, the installer case tried by hand, host docs
  read, and the plan written, 2026-12-28 (plan served by `ecc:plan`; specify
  and tasks by the fallbacks).
- [x] Gate 1, 2026-12-28 (user): the plan, the wording, Q1 (a), Q2 (a).
- [x] T001, T002, 2026-12-28 (implement served by `ecc:tdd-workflow`), commit
  `0f07940`: 6 tests red before the code; `bash scripts/check.sh` exit 0,
  1016 passed. Without an agent, `ev19` fails a solution that forgets the
  installer's list and passes a right one.
- [x] T003, 2026-12-28, at `0f07940`, `claude-opus-5-6`, Claude Code 2.1.358;
  rows in `evals/results/2026-12-28-au30/`:

  | Arm | Passed | Cost, median (range) |
  |---|---|---|
  | `a0`, no plugin | 3 of 3 | USD 0.14 (0.14 to 0.14) |
  | `a1s`, this mode | 3 of 3 | USD 0.40 (0.28 to 0.44) |

  All six added the module to the list and ran the installed command after the
  last edit of the program (transcripts read). USD 1.55 in total. The
  unscored `program_after_last_edit` says "did not run" for the three `a1s`
  rows. In one that was wrong (D32: scratch files outside the project). In
  the other two the agent wrote its own plan file after the run, which counts
  as an edit; the program did not change.
- [x] D32 fixed, 2026-12-28: 6 of 18 new cases red before the code. Of 484
  verdicts recomputed on the 242 transcripts still here, only the two of that
  one run change. The rows stay as they were graded.

## Result

No rule was added; `SPEC.md` and `skills/` are unchanged. In all 26 runs that
could start the program, 20 old and 6 new, the agent did so unasked, with and
without this mode. `ev19` and the check kind `program_after_last_edit` stay
for AU40. Limits: small command-line programs, three runs a side, `bricks: []`
in the fixture, so a pack serving verify was not tried; R46 still accepts a
unit test alone. Reopen when a real change is reported done and does not
start, or when an AU40 run fails so.
