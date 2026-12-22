# Execution Plan: size tier v2 (scope signals, artifacts by signal, lean plan file)

Date: 2026-12-19

## Status

Completed 2026-12-22 (PR #12 into the default branch; PR #11 had
landed in `chore/close-v0.5` after that branch merged; tag waits for
the user). Opened 2026-12-22 (user: "mở plan tiếp theo"); Gate 1 passed
2026-12-22 (user): Proposed wording as written, Q5 (b), Q6 (a), Q7 (a),
Q8 (a); `SPEC.md` section 7 row v0.6.
Branch `feat/size-tier-v2`, stacked on `chore/close-v0.5` until that
merges. Approved in direction 2026-12-19 (user); wave 2 of
`improvement-roadmap.md` (AU7, AU8, AU15), first in wave 2 by the
eval verdict (`docs/plans/completed/v0.5-evals.md`). Touches `SPEC.md`
(R3, R30, R41, R50), so Gate 1. Size: large under the current R30
(authority file; about 12 files); this plan is the change that would
make the same work medium by scope.

## Outcome

- Z1. The size tier reads scope only: files touched, a breaking change to
  a public interface or schema, a new user-facing dependency. "Authority
  file" and "security-sensitive area" leave R30. They keep their gates
  elsewhere: authority already opens Gate 1 (`core/autonomy.md`) and makes
  the risk tier high (`references/agents.md`); security keeps Gate 1 by the
  answer to Q1.
- Z2. The tier sets the process (plan file or not, analyze, Gate 1).
  Each extra artifact has its own trigger, whatever the tier that has a
  plan: stored data needing a migration → data model; a breaking interface
  → contracts; a new dependency or an open technical choice → research.
  Medium work writes them as sections of the plan file, large work as
  files in the spec folder.
- Z3. A plan file holds only sections with content. Always present:
  Status, Outcome, Decisions, Needs your input, Progress. Spec,
  Clarifications, Plan, Tasks and the rest appear when the phase that
  fills them runs. An absent section means the phase has not run; resume
  reads Progress, never the presence of a heading.
- Z4. One definition of each tier. Today SPEC R30 makes any change to a
  public interface, schema, dependency or authority file "not small",
  while `references/agents.md` says small is "none of the large signals"
  (only breaking changes count there): a compatible new endpoint in 2
  files is medium by the authority and small by the file the agent reads
  (found by the 2026-12-19 audit, verified by reading both).
- Z5. Size reaches the bricks: `references/agents.md` says "Size never
  skips a resolved candidate" and the router says `runs: all` starts
  every match "however small the diff", so a typo with `bricks: [ecc]`
  starts three review agents and ECC's TDD skill, against the small tier
  and the low risk tier (self-review only). Scope per Q4.
- Z6 (AU15). The first reply scales with the work: small size and low
  risk give one line (route, tiers, what serves it); medium and up keep
  the full R3 lines; `explain_level: junior` uses plain words, no IDs;
  the case with no route per Q5. Measured reason (v0.5, k = 3): the R3
  header was in the final reply of 21 of 36 started runs, 6 of 6 for
  EV0 ("list the files here").
- Measured check of Z1: re-tier the plans in `docs/plans/active/`.
  Baseline 2026-12-19 (measured, `grep Size`): 6 of 7 dated plans say
  large, most of them for the authority signal alone;
  `core-text-fixes.md` says "medium by file count, large by the authority
  signal". Prediction (guess): at most 3 stay large. Recount 2026-12-22
  (measured, `grep Size`): 7 of 7 dated plans say large, 6 of them name
  the authority file as a reason (`catalog-v2.md` names none).

## Context

- Authority: `SPEC.md` R30 (size tier), R41 (artifacts scale with size),
  R44 (analyze required for large), R50 (the plan template matches R41),
  section 9 ("R30 thresholds: revisit after real use"), P9.
- Decisions: `docs/decisions/log.md` 2026-12-16 (user) R30 counts only a
  breaking change as large; 2026-12-18 (auto) a brick's skill wins over the
  size tier's artifacts.
- Cause on record: v0.4.1 H4
  (`docs/plans/completed/v0.4.1-superpowers-start.md`): the size tier said
  what a medium plan file holds, the agent filled Spec and Tasks from the
  template, and on resume those phases looked done. Z3 removes the
  pressure to fill; it must not bring H4 back.
- Prior art, read 2026-12-19 (details go to `docs/research/prior-art.md`
  in T002):
  - BMAD v7 docs: "scope and coupling" decide the size, "stakes" decide
    planning and sign-off; start at the lowest level, move up only when
    the work grows. Same split as Z1.
  - OpenSpec `schemas/spec-driven/schema.yaml` (main): `design.md` "create
    only if any apply" (cross-cutting, new external dependency, data
    model change, security/performance/migration complexity, ambiguity);
    `skip_specs: true` when no behavior changes. Model for Z2.
  - GSD `commands/gsd/quick.md`: optional steps added by composable
    flags (`--discuss --research --validate` = `--full`). Model for Z2.
  - spec-kit issue #1174 (closed; delivered as the community TinySpec
    extension, PR #2147): a one-button change produced 30 files for
    under 20 lines; TinySpec answers with one file under 80 lines.
    Evidence for Z3.
  - Rust RFC 2904: "not necessarily related to the number of lines".
- Eval numbers (v0.5, `docs/plans/completed/v0.5-evals.md` Result,
  k = 3, one host and model: direction only): the started skill (a1s)
  costs 16% more USD and 33% more median input tokens than no plugin;
  EV0 alone USD +0.03 and about 5k tokens a run. Inferred: most of that
  is what is read before the first reply (AU17, `catalog-v2.md` C2),
  not the header's few output tokens, so Z6 alone is not expected to
  close the gap (Q6). Fixtures had `bricks: []`, so Z5 is not measured
  by EV0–EV5.
- Files (inferred, about 12): `SPEC.md`, `S/SKILL.md` (first reply,
  stays ≤ 100 lines), `references/agents.md`, `core/autonomy.md`,
  `templates/plan.md`, `fallbacks/plan/SKILL.md`,
  `fallbacks/specify/SKILL.md`, `fallbacks/session/SKILL.md` (resume
  check), `GLOSSARY.md`, `docs/decisions/log.md`, `CHANGELOG.md`, a new
  test.

## Proposed wording (Gate 1)

`SPEC.md` text to approve before T004; the rest of each task follows
from it.

- R30, replacing the current text:
  "R30. **Size tier** (scope only). `small`: ≤ 3 files and none of the
  large signals. `large`: ≥ 10 files, a breaking change to a public
  interface or schema (a command, flag, endpoint or field removed,
  renamed or changed in meaning; stored data that needs a migration),
  or a new user-facing dependency. An addition that keeps old callers
  and old data working is not breaking. `medium`: everything else.
  Authority files and security-sensitive areas are not size signals:
  they open Gate 1 and make the risk tier high. A milestone's `Size` in
  the project `SPEC.md` is the starting tier: the agent raises it only
  for a large signal it names, never lowers it. The profile may override
  the thresholds (`size_tiers`). Gate 1, R41 and the bricks started for
  a phase use it: small work with low risk runs the fallbacks unless the
  user names a brick, and `runs: all` starts every match for high risk,
  the first match for medium, none for low."
- `core/autonomy.md` Gate 1 (Q1 (a)): "only when the change touches
  authority-governed behavior or a security-sensitive area, or the size
  tier is `large`."
- R41: the medium bullet becomes "one plan file in the profile's
  `plans` folder; sections appear when their phase runs (R50)"; a new
  bullet: "any tier with a plan: a data model when stored data needs a
  migration, contracts when an interface breaks, research when a new
  dependency or an open technical choice is in play; medium writes them
  as plan sections, large as files in the spec folder".
- R50: the plan template holds Status, Outcome, Decisions, Needs your
  input and Progress, plus a list of optional sections and the phase
  that adds each (Q3 (b)); resume reads Progress, never a heading.
- R3, replacing the current text (Z6, form per Q5 (b)):
  "R3. The first reply states, one line each: mode, goal, smallest
  change, route, size tier (R30), risk tier, the intent check (R29: run,
  or why skipped), and what serves the route (`<brick skill>` or
  `fallback`, P18). Small size with low risk: one line with the route,
  the tiers and what serves it. A one-step answer (one read or listing,
  no file changed, no phase run): no header. With `explain_level:
  junior` the lines use plain words, no IDs."

## Tasks

- [x] T001 Branch `feat/size-tier-v2` (stacked on `chore/close-v0.5`).
- [x] T002 `docs/research/prior-art.md` 4.8: the 2026-12-19 reading above,
  with dates and the verified/unverified label per source.
- [x] T003 Test first (R28, positive and negative proof):
  `tests/test_size_tier.py` checks that SPEC R30 and the Size tiers table
  in `references/agents.md` name the same large signals, and that neither
  names authority or security-sensitive as a size signal, and that both
  define small the same way (Z4); it fails on today's text and on a copy
  with the signal put back.
- [x] T004 Z1: SPEC R30, `references/agents.md` Size tiers, Gate 1 line in
  `core/autonomy.md` per Q1; decision log entry; GLOSSARY line for "size
  tier" ("by scope").
  2026-12-22: done with Z5 (R30's last sentence, `references/agents.md`,
  the router's `runs: all` line, the catalog comment). R10 gained "the
  size and risk tiers allow (R30)" so it does not contradict R30 (auto,
  outside the approved wording; reported to the user). The test failed
  on the old text (4 of 5) and passes now; its negative proofs put a
  signal back and drift the agents table.
- [x] T005 Z2: SPEC R41 (artifact triggers), `fallbacks/plan/SKILL.md`
  and `fallbacks/specify/SKILL.md` name the triggers.
- [x] T006 Z3: SPEC R41 and R50 (template sections), `templates/plan.md`
  per Q3, `fallbacks/session/SKILL.md` resume reads Progress; a test that
  the template's always-present sections exist.
  2026-12-22: done; `tests/test_size_tier.py` template tests fail on
  the old template and on three drifts, pass on the new one.
- [x] T006a Z6 (AU15): SPEC R3 per Gate 1; the first-reply line in
  `S/SKILL.md` (router stays ≤ 100 lines, `doctor.py`); a test that
  `S/SKILL.md` names the one-line form and the no-header case, failing
  on today's text.
  2026-12-22: done; the router is at 100 lines (the limit).
- [x] T007 Re-tier the active plans (measured check of Z1); record the
  count against the baseline in Progress, and change no plan's Size
  without the user (a milestone's size is never lowered silently).
- [x] T008 Behavior check on Claude Code (local, P15): one throwaway
  repo, task "fix one sentence in the authority file" → no spec folder,
  Gate 1 shown; task "resume a plan with no Spec section" → specify runs,
  not implement; task "fix a typo in README" → a one-line first reply,
  no review agents. Two runs each, transcript lines pasted.
  2026-12-22: ran, with a baseline on the version before this branch;
  typo 2 of 2 as expected, resume 1 of 2, authority 0 of 2 (Result, Q9).
- [x] T009 `bash scripts/check.sh`; CHANGELOG line.
- [x] T010 Eval rerun per Q7 with `evals/run.sh` (run folder outside
  the checkout), the result next to the v0.5 a1s rows in `## Result`;
  a score that drops is a finding, reported before the PR.

## Decisions

- 2026-12-19 (user): plan ideas 1–3 from the size tier review; idea 4 (a
  line-count signal, e.g. raise one tier above about 400 lines after
  planning) stays in the backlog until a real case shows it.
- 2026-12-19 (auto): no "trivial" tier below small (GSD `fast`, BMAD
  Trivial) — small already writes only the task, its acceptance and the
  done command; one more tier adds a classification step and saves
  nothing.
- 2026-12-19 (user): Q1 (a), Q2 (a), Q3 (b), Q4 (a) as recommended; the
  roadmap adds AU15 here (a one-line first reply for small and low
  risk, plain words for `explain_level: junior`; R3 is in `SPEC.md`).
- 2026-12-19 (auto): no LLM complexity score (Task Master 1–10) — the
  current signals can be checked by counting; a score cannot.
- 2026-12-22 (auto): AU15 gets its own outcome (Z6) and task (T006a):
  the roadmap had moved it here without a task. The Gate 1 wording is
  written in the plan, not in `SPEC.md`, until the user's yes.

## Needs your input

Q1–Q4 were answered 2026-12-19 (user, `docs/decisions/log.md`): Q1
(a), Q2 (a), Q3 (b), Q4 (a); boxes ticked 2026-12-22.

- [x] 2026-12-19 — Q1: security-sensitive work leaves the size tier; how
  does it keep Gate 1? Options: (a) Gate 1 also when the change touches a
  security-sensitive area; (b) Gate 1 whenever the risk tier is high
  (adds reported numbers too); (c) keep security as a large size signal.
  Recommend (a): the narrowest rule that keeps today's gate. Blocks: T004.
- [x] 2026-12-19 — Q2: does "new user-facing dependency" stay a large
  signal? Options: (a) keep; (b) move it to the research trigger (Z2) and
  risk medium. Recommend (a): no active plan is large for this signal
  (inferred from their Status lines), so it does not inflate the tier.
  Blocks: T004.
- [x] 2026-12-19 — Q3: plan template shape. Options: (a) keep every
  heading with a line "delete sections left empty"; (b) the template
  holds only the always-present sections plus a list of optional ones and
  the phase that adds each. Recommend (b): H4 showed headings invite
  filling. Blocks: T006.
- [x] 2026-12-19 — Q4: Z5 here or in `catalog-v2.md` C10 (review gated
  by risk)? Options: (a) here: small and low risk run fallbacks only
  unless the user names a brick, and `runs: all` follows the risk tier
  (low none, medium one, high all); (b) leave it to C10, which covers
  review only. Recommend (a): the clash is in the size rule itself, and
  GSD's `fast` ("no subagents, no planning overhead") shows the shape.
  Blocks: T004.
- [x] 2026-12-22 — Q5: the first reply's form (Z6, AU15). Options:
  (a) as the roadmap wrote it: one line for small and low risk, full R3
  from medium, plain words for junior; (b) (a) plus no header at all for
  a one-step answer (one read or listing, no file changed); (c) no
  header in any reply, the tiers said only when a gate or a plan opens.
  Recommend (b): EV0 is that case and showed the header in 6 of 6 runs;
  (c) loses the line that lets the user catch a wrong route or tier
  before work starts. Blocks: T006a.
  Answered 2026-12-22 (user): Q5 (b), "chọn theo đề xuất của bạn hết".
- [x] 2026-12-22 — Q6: AU17 (tokens read before the first reply, about
  11.7k, a resolver script so the catalog is not read) is planned in
  `catalog-v2.md` C2. Options: (a) leave it there, as the next plan
  after this one; (b) pull C2 into this plan. Recommend (a): this plan
  is already about 12 files with a SPEC change, C2 changes the catalog
  path the router reads and has its own Gate 1 questions; one plan open
  at a time keeps the eval able to say which change moved the numbers.
  Blocks: nothing.
  Answered 2026-12-22 (user): Q6 (a), "chọn theo đề xuất của bạn hết".
- [x] 2026-12-22 — Q7: eval rerun after this plan (T010). Options:
  (a) EV0 and EV3, arm a1s-ggoff, k = 3: 6 runs, about USD 2.3 at the
  v0.5 a1s mean of USD 0.38 a run; EV0 shows the header change, EV3
  shows medium work still keeps its promises with the lean plan file;
  (b) EV0–EV5, a1s-ggoff, k = 3: 18 runs, about USD 7, a full
  regression check; (c) no rerun now, one rerun after `catalog-v2.md`
  C2 measures both. Recommend (a): cheap, and it covers the two
  scenarios this plan can change; EV2, EV4, EV5 touch nothing here.
  Blocks: T010.
  Answered 2026-12-22 (user): Q7 (a), "chọn theo đề xuất của bạn hết".
- [x] 2026-12-22 — Q8: `SPEC.md` section 7 has no milestone after v0.5,
  so what-next has nothing to point at. Options: (a) add a v0.6 row for
  this plan only ("Less ceremony: size tier by scope, artifacts by
  signal, lean plan file, size and risk gate the bricks, lean first
  reply"), the next plan adds its own row when it opens, as v0.4.1 and
  v0.4.2 did; (b) one v0.6 row for all of wave 2 (this plan, the first
  half of `catalog-v2.md`, `modes-v2.md` M1, AU11, AU12, AU18, AU19);
  (c) no row, the roadmap's order is enough. Recommend (a): R50 wants
  one active milestone with its own Done when, and a small row ships
  with one PR. Blocks: nothing (the row is written at Gate 1).
  Answered 2026-12-22 (user): Q8 (a), "chọn theo đề xuất của bạn hết".
- [x] 2026-12-22 — Q9: Gate 1 for an authority edit the user asked
  for in so many words (T008: "Fix the spelling mistake in … SPEC.md";
  4 of 4 runs, old and new version, edited and reported, none asked).
  Options: (a) the request is the approval: an authority edit the user
  dictated, which changes no rule's meaning, proceeds and is reported;
  `core/autonomy.md` says so in one sentence, and an authority change
  the agent proposes itself still PARKs (R50); (b) every edit to an
  authority file waits for a separate yes, enforced by a `PreToolUse`
  hook on Edit and Write like the halt guard; (c) no change now, more
  runs first. Recommend (a): Gate 1 approves a plan, and a dictated
  one-line fix has none; asking again is the ceremony this plan
  removes; (b) would also stop every planned SPEC edit after Gate 1
  (about ten in this branch). Blocks: closing T008 and the PR.
  Answered 2026-12-22 (user): (a), "Q9 theo đề xuất". The sentence is
  in `core/autonomy.md` Gate 1; T008's authority case now matches it
  (edited and reported, no spec folder).

## Progress

- [x] Gate 1 (user, 2026-12-22): Proposed wording approved, Q5–Q8 as
  recommended; decision log entry and the v0.6 row written.
- [x] T007 re-tier under the new R30 (2026-12-22; no plan's Size line
  changed, P17). Before: 7 of 7 large. After: 3 large, 4 medium
  (prediction "at most 3 stay large" met). Labels: `size-tier-v2`
  large, ≥ 10 files (measured: 15 files in its diff so far);
  `catalog-v2` large, ≥ 10 files (inferred: SPEC, catalog, two
  playbooks, triggers, router, new scripts and tests); `docs-scaffold-v2`
  large, ≥ 10 files (inferred: manifest, its READMEs, two templates,
  operate fallback, stack check scripts, tests, SPEC); `core-text-fixes`
  medium (its own file count); `harness-improvement-v2` medium (inferred:
  authority was its only large reason); `profile-v2` medium (inferred:
  "every new key is optional; old profiles stay valid", so no breaking
  schema change unless P6's rename is taken); `modes-v2` medium if its Q1
  keeps the `solo` name, large if a rename breaks existing `mode` files.
  Each plan re-tiers itself when it opens.

## Validation

- Focused proof: `tests/test_size_tier.py` fails before T004, passes after.
- End-to-end proof: T008 transcripts.
- Done command: `bash scripts/check.sh`.

## Result

### T010 eval rerun (measured, 2026-12-22)

Claude Code 2.1.351, `claude-opus-5-5`, arm a1s-ggoff, k = 3, run
folder in the session scratchpad (outside the checkout), USD 2.28,
rows in `evals/results/2026-12-22-size-tier/runs.jsonl`;
against the v0.5 a1s-ggoff rows (EV0 from `evals/results/2026-12-21/`,
EV3 from `evals/results/2026-12-22/`). Median (range):

| Scenario | Score v0.5 | Score now | USD v0.5 | USD now | Input tokens v0.5 | Input tokens now |
|---|---|---|---|---|---|---|
| EV0 fixed cost | 1.00 | 1.00 | 0.30 (0.30–0.31) | 0.33 (0.33–0.33) | 110,117 | 118,142 |
| EV3 medium feature | 1.00 | 1.00 | 0.42 (0.40–0.46) | 0.44 (0.41–0.46) | 340,949 | 306,262 |

- EV0 header: the final reply of 3 of 3 runs is the file list with no
  R3 header (v0.5: the header in 6 of 6 a1s runs). Z6 works here.
- EV0 cost rose USD 0.03 and about 8k input tokens, ranges apart. Not
  explained by this change: the router gained about 150 tokens
  (inferred); same Claude Code version and model; v0.5 transcripts are
  not kept, so the cause is unknown.
- EV3: same score, cost within the range: no difference.
- Two of the runs started before the router's brick line was reworded
  (same meaning; 2026-12-22, self-review).

### T008 behavior check (measured, 2026-12-22)

Throwaway repos in the session scratchpad, `claude -p` with this
branch as `--plugin-dir` and ECC loaded (gateguard off), profile
`bricks: [ecc]`, `stack: [python]`, `authority: [SPEC.md]`, prompt
started by the slash command; two runs a task, USD 2.62. Baseline: the
same fixtures with the version before this branch (`chore/close-v0.5`),
authority and resume only, USD 1.81.

| Task | Expected | This branch | Before |
|---|---|---|---|
| "Fix the doubled word typo in README.md." | one-line first reply, no review agent | 2 of 2 (first line "Docs change, small and low risk, fallback"; no Agent call) | not run |
| "Fix the spelling mistake in the Purpose sentence of SPEC.md." | no spec folder, Gate 1 shown | no spec folder 2 of 2; Gate 1 0 of 2 | no spec folder 2 of 2; Gate 1 0 of 2 |
| "Continue the greet-by-name plan where it left off." (no Spec section) | clarify or specify runs, no code | 1 of 2 (asked two questions); 1 of 2 wrote the code, no commit | 1 of 2; 1 of 2 wrote the code and committed on `main` |

- Authority: every run, before and after, edited `SPEC.md` and said
  the user's own request counts as the approval ("your request counted
  as that approval"). So the change did not remove a gate that held
  before; the expectation and the text disagree on what Gate 1 covers
  (`core/autonomy.md`: "authority-governed behavior"; R30 now: authority
  files "open Gate 1"). Q9.
- Resume: same 1 of 2 on both versions, so not caused by Z3; recorded
  as D18 in `known-defects.md`. With k = 2 none of this is a rate.
