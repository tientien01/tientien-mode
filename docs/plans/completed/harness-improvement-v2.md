# Execution Plan: harness improvement v2 — measure, cluster, verify

Date: 2026-12-18

## Status

Completed 2026-12-23 without HI8 (Q5 (b), Result below). Opened 2026-12-22
(user: "mở bước 10 harness-improvement-v2"),
roadmap priority step 10; branch `feat/harness-improvement-v2`. Gate 1
passed 2026-12-22: it changes R24 and R27 (`docs/spec/harness.md`), the playbook, an
adapter, and adds a hook. Size: large (authority file).

### In plain words

Today the harness only learns from what someone writes into
`friction.md`. This plan makes it also count waste in the session logs
(failed calls, repeated identical failures, re-reads, oversized output),
group every signal by kind, and prove a fix with 3 runs before and 3
after instead of one rerun. A hook reminds the agent when it repeats the
same failing call or re-reads an unchanged file (Q3 decides whether it
may also block). Order: research note → kinds → metrics script → R27 and
the playbook → hook → one real run on this repo as the proof.

## Outcome

`playbooks/harness-improvement.md` finds waste the agent does not feel
(tool calls, hook denials, oversized output) as well as the friction it
does, groups both by kind, and proves a change helped with repeated runs
against the old harness, not one rerun. Concretely, when this plan opens:

- HI1. Step 1 reads a fixed set of tool-call metrics from the host's
  transcripts beside `friction.md`; a metric counts as a lesson only when
  it is off in two or more sessions.
- HI2. Friction lines and metric findings carry one kind from a short list,
  and triage reports them grouped by kind.
- HI3. A harness change is verified with k ≥ 3 runs on the old harness and
  k ≥ 3 on the new, reported as counts and spread; one fresh rerun is no
  longer enough to mark it `keep`.
- HI4. A change keeps the existing tests and gates green; a red one is
  reverted by its commit before it is reported.
- HI5. On Claude Code, the host's `/insights` report is an optional input
  the user runs; its suggestions are drafts, never rules.
- HI6. Automatic text optimization from traces stays in the backlog.
- HI7. HI1's metrics include four waste detectors with one stated method:
  retry loops, re-reads with no edit between, tool output carried
  forward, and resend ratio.
- HI8. A repeated identical failing call, or a third read of an unchanged
  file, gets a reminder from a hook, not only a line of text; the hook
  never blocks (Q3 (b)).

## Baseline

Measured 2026-12-18 on this repo's 14 transcripts; the full numbers are
in `docs/plans/completed/v0.5-evals-backlog.md` (Baseline). The ones this
plan acts on: 14% of model turns call more than one tool; 136 of 152
failed calls were hook denials; 154 tool results over 4 KB carry 68% of
tool-output bytes; `friction.md` held 0 lines before 2026-12-18 although
the done command failed about 20 times (inferred).

### Baseline refresh, 2026-12-22

Measured over this repo's 34 transcripts (29 with tool calls), read
locally only. Corrected the same day with `scripts/tool_metrics.py`
(T004): the first count used `evals.py` `read_transcript`, which keeps
duplicated `tool_use` blocks, and did not split hook denials from real
repeats; the first figures (30 repeats, 61 re-reads) were wrong:

| Metric | Value |
|---|---|
| Tool calls | 2,935 (the first count, 3,627, counted 737 duplicated `tool_use` blocks) |
| Model turns with more than one call | 107 of 2,088 turns with a call |
| Failed calls | 334, of which 283 (85 %) hook denials |
| Results over 16 KB | 28, in 13 sessions |
| Same call failing again, identical input, not a hook denial | 7, in 5 sessions |
| Same call denied by a hook again (first-touch gates retry by design) | 67, in 15 sessions |
| Read of a file already read, no Edit or Write between | 10, in 4 sessions |
| `friction.md` lines (all time) | 19 `check failed`, 1 `user corrected the agent`, 1 `reviewed` |

Reading of it (inferred): most `check failed` lines are the red step of
test-first work, not mistakes, so the friction hook's signal needs the
kind and the next green run beside it before triage counts it (HI2).
`scripts/evals.py` already computes calls, parallel turns, failures,
denials and big results; HI1 and HI7 extend it rather than add a script
(Q2).

## Spec

- **HI1 — tool-call metrics as a triage source.**
  - Metrics, one fixed method: model turns, tool calls, % turns with more
    than one call, hook-denied calls, failed calls by tool, results over
    16 KB, re-reads of a file already read, done-command failures.
  - Source: the transcripts where the host adapter says they are
    (`adapters/hosts/claude-code.md` names `~/.claude/projects/...`).
  - No runtime for users (R54): the agent reads and counts, or a POSIX
    `sh` counter if one stays simple (`grep -c '"is_error":true'`). This
    repo may keep a Python script under `scripts/` as dev tooling.
  - Learned from: Anthropic "Writing effective tools for agents" (calls,
    runtime, tokens, error types per task).
- **HI2 — kinds, then clusters.**
  - Kinds: user correction, wrong approach, gate or check failed, tool
    failed, hook denied, output too large, turns or tokens over budget, no
    route fit. One kind per line, next to the rule field of v0.4.2 L2.
  - Triage batches the lines and metric findings, then groups by kind and
    rule, strongest group first.
  - Learned from: Claude Code `/insights` (friction by type), Transluce
    Docent (batch, extract, cluster).
- **HI3 — repeated runs with a baseline arm.**
  - R27 changes: `keep` needs k ≥ 3 runs per arm (old harness from the
    commit before the change, new harness), same scenario and model;
    report counts (for example "3 of 3 vs 0 of 3") and tokens and turns
    as mean and spread. Fewer runs stay `pending`.
  - Learned from: ECC `harness-optimizer` (pass@k, pass^k, three trials),
    skill-creator (with-skill and baseline launched together, tokens and
    duration saved per run, mean ± stddev, flaky and non-discriminating
    checks flagged). v0.4.1 used 2 runs per arm.
- **HI4 — regression and revert.**
  - The done command and the existing hook tests pass after the change;
    otherwise revert its commit and report it as `remove`.
  - Learned from: ECC `harness-optimizer` (snapshot, regression evals,
    restore on failure). Our equivalent is one commit per change (R25).
- **HI5 — `/insights` as an input.**
  - `adapters/hosts/claude-code.md` names it; the playbook asks the user
    to run it (`start: user`); each suggestion goes through triage like
    any other evidence. Its write-ups warn that generated rules can encode
    a bad habit.
- **HI6 — backlog: automatic optimization.**
  - GEPA (gepa-ai/gepa, ICLR 2026) evolves any text, prompts or configs,
    from execution traces with reflective mutation and a Pareto front.
    Not now: P12 and R25 (the user approves every harness change), and
    the cost of many runs. Revisit after v0.5 evals exist.

- **HI7 — waste detectors (added 2026-12-18, token-waste research).**
  - Retry loops: join `tool_result` with `is_error: true` to its
    `tool_use`; count the same command failing 2+ times per session and
    the context resent by each repeat.
  - Re-reads: per file path, in order, a Read after a Read with no Edit,
    Write or MultiEdit between. Shell edits (`sed -i`) are missed, so
    report it as a heuristic (P14).
  - Carried output: result size (bytes / 4) × later requests in the
    session, grouped by tool name; the largest carriers first.
  - Resend ratio: input-side tokens summed over requests / peak single
    request; also count cache rebuilds (a request where over half the
    context is written to cache again).
  - Counting rule: one API response spans several JSONL lines; dedupe by
    message id plus request id before summing (the source shows a 23%
    overcount without it).
  - Learned from: Entelligence "Where AI coding agents waste tokens: 6
    patterns" (dev.to, read 2026-12-18; its numbers come from synthetic
    sessions); a preliminary Mini SWE Agent study put read-type
    operations at 76.1% of tokens (secondary source, not verified).
- **HI8 — loop breaker hook (added 2026-12-18).**
  - A PostToolUse and PostToolUseFailure hook keeps a per-session count
    of failing calls by tool and input hash, and of reads by path since
    the last edit. Second identical failure: a reminder to change the
    approach, naming the tool. Third read of an unchanged file: a reminder
    that it is already in context. It never denies a call (Q3 (b)); a deny
    step is added only if the k = 3 runs show the reminder does not cut
    repeats.
  - Starts in this repo's `.claude/settings.json` (R53); POSIX `sh`
    (R54); proof with a positive and a negative case (R28).
  - Covers the gap that "stuck after two failed fixes"
    (`references/agents.md`) and "never re-read a range"
    (`core/principles.md`) are text only.
  - Learned from: claude-code issues #46968 (one subagent, 101,646 tokens
    over 30 calls in an edit-retry loop), #72417, #53578; AutoForge PR
    #312 (a hook that stops stale-file retries after two failures).

Rejected:
- A live event dashboard (disler multi-agent observability): transcripts
  already hold the events on Claude Code; a server is out of scope
  (SPEC 5.3: no server in v0.x).

## Clarifications

### 2026-12-18

- Q: Should harness improvement measure tool calls and act on what is
  not optimal? → A: create the plan (user); recommended answer recorded
  in `v0.5-evals-backlog.md` Q2.

## Plan

- Principles check before design: P11 (structure before prose) kept: the
  fixes found by HI1 still follow the playbook's order. P12 and R25 kept:
  nothing applies itself. P14, P15 kept: metrics carry labels and their
  evidence level. R54 kept: no runtime for users. R34 kept: transcript
  locations and `/insights` live in the host adapter.
- Design: text changes in `playbooks/harness-improvement.md` (steps 1 and
  4), `templates/friction.md` (kind field), `SPEC.md` R27 and R24,
  `adapters/hosts/claude-code.md` (transcripts, `/insights`); tests in
  `tests/test_learning_shape.py` for the playbook shape; optionally
  `scripts/tool_metrics.py` for this repo.

## Tasks

- [x] T001 Branch `feat/harness-improvement-v2`; Gate 1 passed 2026-12-22.
- [x] T002 `docs/research/prior-art.md` (4.13): the sources above, each
  `verified` or `inferred`, dated.
- [x] T003 HI2: kind list in `templates/friction.md` and SPEC R24.
- [x] T004 HI1: playbook step 1 and the adapter's transcript note; this
  repo's metrics script if kept.
- [x] T005 HI3, HI4: SPEC R27 and playbook step 4; tests first in
  `tests/test_learning_shape.py`.
- [x] T006 HI5: adapter line (`/insights` marked not verified).
- [x] T006a HI7: the four detectors in this repo's metrics script (Q2),
  tests first with a fixture transcript holding one case of each.
- [x] T006b (dropped for now, Q5 (b); revisit in the Result) HI8: hook script and tests (repeat failure, re-read, and a
  negative case where a retry follows an edit); this repo's
  `.claude/settings.json` first.
- [x] T007 `bash scripts/check.sh`; CHANGELOG line.
- [x] T008 (dropped for now with HI8, Q5 (b)) Dogfood: one harness-improvement run on this repo with HI1–HI4,
  its report kept in this plan's Result.

## Risks And Recovery

- More runs cost tokens: k = 3 only for the change under test, on one
  scenario that reproduces the friction.
- Metrics from transcripts depend on the host's file format: the adapter
  owns the parsing notes; a format change breaks only that adapter's step.
- Transcripts hold private text: read only this project's folder, never
  across projects (pstack reflect gives the same rule).

## Unknowns

- U1: does Codex keep transcripts in a form the agent can count? Check in
  `adapters/hosts/codex.md` sources; until then HI1 is Claude Code only.
- U2: k = 3 enough? Decide from the spread seen in T008.

## Decisions

- 2026-12-18 (auto): one plan for HI1–HI6, after v0.4.2; E5 of the v0.5
  backlog points here.
- 2026-12-18 (user): HI7 and HI8 added from the token-waste research
  (recorded only, not started). The output filter hook went to
  `v0.5-evals-backlog.md` E6; cache rules to `core-text-fixes.md` K6.

## Needs your input

- [x] 2026-12-18 — Q1: k for HI3. Options: (a) 3 per arm; (b) 5 per arm;
  (c) 2 per arm as in v0.4.1. Recommend (a): the smallest count that
  shows spread, as ECC and skill-creator use. Blocks: T005.
  Answered 2026-12-22 (user): (a) 3 per arm, as `v0.5-evals.md` used.
- [x] 2026-12-18 — Q2: keep a Python metrics script in this repo's
  `scripts/` (dev only, like `doctor.py`)? Recommend yes: the session's
  ad-hoc script was rewritten twice to fix counting bugs (tags, parallel
  turns); a tested script avoids that. Blocks: T004.
  Answered 2026-12-22 (user): yes, with tests, dev only; reuse
  `scripts/evals.py` where it fits.

- [x] 2026-12-22 — Q3: may the HI8 hook block a call, or only remind?
  Options: (a) remind at the 2nd identical failure or 3rd unchanged
  read, deny at the 3rd failure (the Spec as written); (b) remind only;
  deny is added later if the k = 3 runs show the reminder does not cut
  repeats; (c) drop HI8 for now. Recommend (b): the last blocking hook in
  this repo (gateguard, backlog Q1) cost +40 % tokens with 27 denials and
  caught nothing, and a re-read is sometimes right (after a compaction);
  a reminder costs one line and HI3's runs measure whether it is enough.
  Blocks: T006b.
  Answered 2026-12-22 (user): (b) remind only.
- [x] 2026-12-22 — Q4: the dogfood proof (T008, HI3) runs k = 3 on the old
  and k = 3 on the new harness, one scenario. Options: (a) one eval
  scenario that reproduces a repeated failing call (new `evals/ev12`);
  (b) reuse an existing scenario (`ev3`) and count repeats there.
  Recommend (a): no existing scenario produces the repeat, so (b) could
  not show a difference. Cost: USD 0.36 a run in the last full slice (72
  runs, USD 25.70, `v0.5-evals.md`) and 0.50 in `evals/ev6`, so about
  USD 2–3 for 6 runs (inferred). Blocks: T008.
  Answered 2026-12-22 (user): (a) a new scenario `evals/ev12`.

- [x] 2026-12-22 — Q5: keep HI8 and `evals/ev12` now that the corrected
  count is small? Q3 and Q4 were answered on the first count (30
  repeated failures, 61 re-reads); the corrected count is 7 repeats in
  5 of 29 sessions and 10 re-reads in 4 (measured). Both still pass HI1's
  rule (off in two or more sessions), but the expected gain is about a
  quarter of what was shown. Options: (a) keep both as answered (hook
  reminds, ev12 proves it, USD 2–3); (b) drop HI8 and ev12 for now:
  ship HI1–HI5 and HI7, and let the metrics script count repeats for a
  few weeks; build HI8 if the count grows; (c) keep the hook, drop ev12,
  and prove it with the script's before/after count on real sessions.
  Recommend (b): 7 repeats in 29 sessions does not justify a new hook
  and an eval yet, and the script now measures it for free. Blocks:
  T006b, T008.
  Answered 2026-12-23 (user): (b) drop HI8 and ev12 for now.

## Progress

- [x] Gate 1 passed 2026-12-22 (user: "duyệt plan, chọn theo khuyến nghị"):
  Q3 (b), Q4 (a).
- [x] T003 HI2: nine kinds in `templates/friction.md`, R24 and
  `tt_hook.sh` (`FRICTION_KINDS`); session start prints `friction kinds:`
  per kind, largest first, `other` for the rest; tests failed first (2 of
  3), pass now; the hook's two written strings stay kinds (test).
- [x] T004, T006a HI1, HI7: `scripts/tool_metrics.py` (dev only, imports
  `evals.py` helpers) with `tests/test_tool_metrics.py` (one case of each
  detector, negative cases; a broken re-read detector fails the test).
  Script written before its tests, so the red step was shown by breaking
  it, not by a first run. Real run corrected the baseline (above) and
  raised Q5. Playbook step 1 counts and groups by kind; the adapter
  holds the counting rules (dedupe by id, denials apart).
- [x] T005 HI3, HI4: R27 (`docs/spec/harness.md`) and playbook step 4:
  `keep` needs k ≥ 3 runs per arm against the old harness; a red done
  command or hook test reverts the change. Shape tests failed first (2),
  pass now.

## Validation

- Focused proof: shape tests for playbook steps 1 and 4 and R27
  (`tests/test_learning_shape.py`), kind tests (`test_session_state_hook.py`,
  `test_friction_hook.py`), `tests/test_tool_metrics.py`; each failed
  first, except the metrics tests, shown to catch a broken detector.
- End-to-end proof: the real run of `scripts/tool_metrics.py` over this
  repo's 34 transcripts (Baseline refresh), which also corrected the
  plan's first count. T008 was dropped with HI8 (Q5 (b)).
- Done command: `bash scripts/check.sh` green after every commit; last
  run 432 passed (local, not a CI run).

## Result

Shipped HI1–HI5 and HI7 on `feat/harness-improvement-v2`: friction kinds
counted at session start, triage that counts tool-call metrics and skips
the red step of test-first work, `keep` only after k ≥ 3 runs per arm
with revert on a red check, and a tested metrics script for this repo.
Not shipped: HI8 (loop reminder hook) and `evals/ev12`, dropped for now
because the corrected count is small (7 repeated failures in 5 of 29
sessions, 10 re-reads in 4; measured 2026-12-22). HI6 stays in the
backlog. Revisit HI8 when `scripts/tool_metrics.py` shows repeated
failures in at least half the sessions of a month, or by 2027-01-23,
whichever comes first. Limits: the metrics read Claude Code transcripts
only (U1, Codex unchecked); `/insights` is named but not verified; k = 3
(U2) is not yet tested on a real harness change.
