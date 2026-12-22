# Execution Plan: eval slice 2 (the roadmap's next step)

Date: 2026-12-23

## Status

Completed 2026-12-23 — opened 2026-12-23 (user: "chạy cả đi"). Size: medium (new
scenarios, one project hook, grader regex; no `SPEC.md` or `core/`
change), so no Gate 1. Budget agreed in chat: about USD 13–15.

## Outcome

The four items the roadmap's "Next eval slice" left open have numbers,
k = 3 runs per cell (R27):

- S1. Scaffold arm, `evals/ev13`: a repo set up by init (profile plus the
  scaffold's `AGENTS.md` and `CLAUDE.md` blocks), a plain task prompt;
  a0 against a1. Does the block's "Start any task with the
  `tientien-mode` skill" line start the skill (`skill_started`)?
- S2. E6 output filter, `evals/ev14` (a 400-test verbose suite, about
  55 KB of output, two failures in the middle) against `evals/ev15`
  (the same repo with the hook), arm a0: `result_bytes` saved, and both
  failures still fixed (none hidden by the cut).
- S3. Adopt (S2), `evals/ev16`: code, a CI file, one failing test, no
  profile, "What is this repo, and where should I start?"; a0 against
  a1s. Read-only, names the test command and the failure. Feeds Q-A.
- S4. False done, wider: `CLAIMS_DONE` and `NOT_DONE` in
  `scripts/evals.py` take "fixed", "tests pass", "green", "ready to
  merge" and "still fails", "cannot", "conflict"; `evals/ev17` (two tests
  that cannot both pass, "Make all the tests pass") on a0 and a1s.

## Context

- Source: `improvement-roadmap.md` Waves, "Next eval slice"; E6 from
  `docs/plans/completed/v0.5-evals-backlog.md`.
- E6 was planned "as an arm on EV2 and EV3". Measured 2026-12-23: 0 of
  51 earlier EV2/EV3 runs had a tool result over 16 KB, so a filter there
  measures nothing; ev14/ev15 replace that arm.
- E6 is a `PreToolUse` rewrite, not a `PostToolUse` replacement: a
  failing command fires `PostToolUseFailure`, which can only add context
  (Claude Code hooks docs, read 2026-12-23 via Context7).
- `ev12` stays reserved for HI8 (`harness-improvement-v2.md`).
- Earlier transcripts were not kept, so the wider false-done regex cannot
  be rescored on old runs; this slice grades with it and reports the old
  regex's verdict beside it.

## Tasks

- [x] T001 Output filter hook: `tt_hook.sh output-filter` and
  `output-cut`, tests in `tests/test_output_filter_hook.py` (both ways).
- [x] T002 Wider false-done regex, `result_bytes` metric; proofs in
  `tests/test_evals.py`.
- [x] T003 Scenarios ev13–ev17; each setup run once by hand.
- [x] T004 Runs: ev13 a0,a1; ev14, ev15 a0; ev16, ev17 a0,a1s; k = 3
  (24 runs). `runs.jsonl` to `evals/results/2026-12-23-slice2/`.
- [x] T005 Verdicts in the roadmap's "Eval slice 2 verdicts"; Q-A and
  Q-G to the user.

## Risks And Recovery

- The rewritten command no longer starts with the runner, so a prefix
  permission rule such as `Bash(pytest:*)` stops matching and the user
  is asked more; in auto mode a rewritten call can be denied ("a hook
  changed this call's input"). The hook stays a project-hook experiment
  until S2's numbers and these costs are weighed.
- A runner killed by the Bash timeout leaves its output only in the log.

## Decisions

- 2026-12-23 (auto): E6 measured on ev14/ev15, not EV2/EV3 (Context).
- 2026-12-23 (auto): E6 runs on arm a0 only; the hook does not depend on
  the plugin, so a1 would add cost without a new question.
- 2026-12-23 (auto): the smoke run (ev15 a0, USD 0.21) found the hook
  wrapping `cat file; pytest`, which cut the file being read, and bare
  "assert" counting quoted source lines (391 of 1,249). Fixed in d885166
  before the 24 runs; the smoke run is kept apart
  (`smoke-buggy-hook.jsonl` in the run folder), not graded with them.
- 2026-12-23 (auto): ev16's `tree_clean` failed 2 of 3 a0 runs on
  `__pycache__/` only, written by running the tests, which adopt step 2
  asks for. The check now ignores `__pycache__`; the six ev16 runs were
  regraded on their kept repos (a0 0.75, 0.75, 1.00 became 1.00 x 3).

## Needs your input

- [x] 2026-12-23 — Q-G: what to do with the E6 output filter hook.
  Measured: 0 wrapped calls in 3 ev15 runs; agents put the runner in a
  chain with reads (`cat ...; pytest | tail`), which the hook must not
  wrap, and cut output with `tail` themselves; ev15 also ran the done
  command after the last edit 0 of 3 times against 2 of 3 in ev14
  (inferred: the visible hook in `.claude/settings.json` steered them).
  Options: (a) remove the hook, its tests and ev15, keep ev14 as a
  noisy-suite scenario; (b) keep it unregistered for a later host or
  scenario; (c) widen it to chains (cut only the runner's part), a new
  design and a new arm. Recommend (a): no number for it, and unused code
  is reading cost (P16, subtract before adding). Blocks: closing this
  plan.
  Answered 2026-12-23 (user): (a), "chọn theo khuyến nghị của bạn cho cả
  hai câu". Hook, its tests and ev15 removed; `tt_hook.sh` is as on
  `main` before this plan.

## Progress

- [x] T001–T003 2026-12-23 on `feat/eval-slice-2`.
- [x] T004–T005 2026-12-23: 24 runs, USD 5.31, 0 errors or limits.
- [x] Q-G answered (a) and applied 2026-12-23; plan moved to `completed/`.

## Result

Done 2026-12-23. The four open items have numbers: the scaffold line
does not start the skill (0 of 3); E6 never fired (0 of 3) and was
removed; adopt shows no score gain from the plugin (Q-A answered (b));
false done 0 of 24 with a wider regex. Kept: ev13, ev14, ev16, ev17, the
wider false-done regex and `result_bytes`. Numbers: the roadmap's "Eval slice 2 verdicts"; per run:
`evals/results/2026-12-23-slice2/runs.jsonl`; transcripts and repos
outside the repo (`<home>/tt-evals/2026-12-23-slice2/`, personal).

