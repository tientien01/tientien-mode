# Execution Plan: modes v2 — independent checks in solo, honest team, switch suggestions both ways

Date: 2026-12-18

## Status

Completed 2026-12-22 (user accepted Q6 (a)); opened the same day on
`feat/modes-v2`, Gate 1 passed, closed on `chore/modes-v2-close`. M2 and
M4–M6 stay parked for the next eval slice (`improvement-roadmap.md`).
Was: opened 2026-12-22 on `feat/modes-v2`; Gate 1 passed the same day.
Scope this time (roadmap priority step 7, D3): M1 and M3 only; M2,
M4–M6 wait for the next eval slice (T004–T006 parked). Touches `SPEC.md`
R20 (D2), so size large and Gate 1.

## Outcome

- M1. Solo says what checked the work (rewritten at opening, Q3, D1):
  medium ends at self-review and the quality gate, and the report says
  "no independent review (solo)"; at high risk the reply suggests, in
  one line, a second-model review the user starts. No same-model
  Reviewer subagent is added; R18 unchanged.
- M2. When every checking role runs on the Builder's model, the agent
  says so: the check differs in context, not in model.
- M3. "Team" no longer means two things: a second person committing
  leads to `playbooks/join.md`, not to the agents mode; the agents mode
  may get a new name.
- M4. High risk work in solo protects its tests with
  `tt_guard --protect`.
- M5. Optional: the host adapter suggests the host's read-only mode for
  W2 and W5.
- M6. Mode suggestions run both ways, from one table, and respect
  `declined.md`.

## Context

- Authority: `SPEC.md` section 2 (team = 2–5 people sharing a profile),
  R18 (solo: read-only Scout only), R19 (team roles, guard, ≤ 2 review
  rounds), R20 (the agent never changes mode; in solo it may suggest
  `team` in one line), R11, R40 (host terms only in adapters), P13, P19.
- Review of 2026-12-18, measured on the text:
  - `references/agents.md`: self-review "counts as independent? no";
    the risk tiers ask medium for "+ one independent review" and high
    for "+ Test-author first, + cross-model review"; in solo "the main
    thread plays every role except Scout". So solo medium and high work
    has no independent check, and nothing says so.
  - `tt_guard --protect` runs in team only; in solo the contract rule
    (no loosened tests) is text only.
  - This repo's profile maps all six roles to `claude`: in team, Reviewer
    and Skeptic differ from the Builder in context only, unannounced.
  - `core/triggers.md:16` maps "a second person committing" to "Team
    mode and `playbooks/join.md`": people and agents mixed.
  - Solo → team suggestions: only `SKILL.md:44-46` (large separable
    work, two failed fixes, design fork, branch review before a PR) and
    `triggers.md:16`. The `SKILL.md` one is outside the triggers table,
    so it does not read `declined.md` (inferred: may repeat after a no).
  - Team → solo: no rule anywhere (grep over the skill). Only the
    one-shot form `/tientien-mode team <task>` restores the previous
    mode; `playbooks/join.md:19` asks a newcomer, default solo.
  - High risk is not among the team triggers although solo cannot run
    its roles.
- Related: `docs/plans/active/profile-v2.md` P5 (shorter `roles`) and P2
  (personal layer, where `mode` may live).
- Survey, 2026-12-18 (to `docs/research/prior-art.md` when this plan
  opens):
  - Task modes chosen by the user: Aider `code`, `architect`, `ask`,
    `help` (`/ask` for one message, `/chat-mode` for the session;
    architect pairs an architect model with an editor model); Roo Code
    Code, Architect (edits `.md` only), Ask, Debug, Orchestrator, custom
    modes from tool groups, and `switch_mode` needs the user's approval;
    Cline Plan (no edits, no commands) and Act, optional different
    models; Cursor Agent, Ask, Plan.
  - Permission modes owned by the host: Claude Code `default`,
    `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`; Codex
    sandbox `read-only`, `workspace-write`, `danger-full-access` with
    approval `on-request`, `never`.
  - Process scale: BMAD tracks Quick Flow, BMad Method, Enterprise,
    chosen by the user, upgradable.
  - tientien-mode keeps these axes elsewhere on purpose: task type by
    routing (S → W), autonomy by PROCEED/PARK/HALT and the gates, scale
    by size tiers chosen from file counts. Only who checks whom is a
    mode.

## Spec

- **M1 — solo says what checked the work** (rewritten 2026-12-22 from
  Q3 and D1; the first draft's same-model Reviewer subagent is dropped).
  - `references/agents.md`, under the risk tiers, proposed wording:
    "In solo (SPEC R18) no independent review runs. Medium ends at
    Builder self-review and the quality gate; the report says `no
    independent review (solo)`. High: the main thread writes the
    acceptance tests before the code, and the reply suggests, in one
    line, a second-model review the user starts (`Second model` below)."
  - `SPEC.md` R20, proposed wording (D2): "The agent never changes mode
    itself; in solo it may suggest, in one line, `team` when a team
    trigger fires, or a second-model review the user starts when the
    risk tier is high." Decision log line in the same commit.
  - Writer agents in solo (AU10, second half): `ecc:doc-updater` and
    `ecc:refactor-cleaner` edit files but carry no `when: {mode: team}`,
    so solo can start them against R18. Add `when: {mode: team}` (data
    only; their phases fall back in solo).
  - Cost: none at medium; one line at high.
- **M2 — say when checks share the Builder's model.**
  - At the first reply of a team task, and in the session-state hook,
    name the checking roles whose runtime equals the Builder's: "Reviewer:
    same model, fresh context". Read from `roles` (or the local layer of
    `profile-v2.md` P2).
- **M3 — separate people from agents.**
  - `triggers.md`: "a second person committing" suggests
    `playbooks/join.md` only.
    Proposed row: "| A second person committing to the repo |
    `playbooks/join.md` for them; no mode change |".
  - Naming: kept `solo` / `team` (Q1 (a)); no rename, no aliases.
- **M4 — guard in solo for high risk.** The agent writes the acceptance
  tests first, then runs the Builder step under `tt_guard --protect` on
  those test files; the done command stays the gate.
- **M5 — optional, read-only enforcement for W2 and W5.** The host
  adapter suggests the host's read-only mode (Claude Code `plan`, Codex
  `read-only` sandbox) for questions and audits; the core says only
  "read-only work", never the host term (R11, R40).
- **M6 — one suggestion table, both ways.**

  | Situation | Suggest |
  |---|---|
  | High risk (reported numbers, security or secrets, data loss, authority-governed behaviour) in solo | Team, or one-shot team for this task |
  | Large and separable work in solo | Team (parallel Builders in worktrees) |
  | Two failed fixes, a design fork, branch review before a PR, in solo | Team (as today) |
  | Team, and the task is low risk, a W2 question or W6 docs | Solo for this task |
  | Team, and every checking role shares the Builder's model (profile or quota), task not high risk | Solo; say why (M2) |
  | Team, and the context-budget hook warns | One-shot team per task instead of team for the session |
  | A second person committing | `playbooks/join.md` for them; no mode change |

  - The table moves into `core/triggers.md` (or a Mode section next to
    it), so every row reads and writes `declined.md`; `SKILL.md` keeps
    one line pointing to it.
  - Every row is a suggestion; R20 holds (the agent never switches).
    Open question Q2 below: may the agent run one task in solo on its
    own when the task is read-only (W2)? That lowers autonomy, but it
    still changes R20.

Rejected:
- User-chosen task modes (Ask, Architect, Debug, Plan): routing S → W
  already picks the type; a mode the user forgets to switch is a known
  failure in tools that have them.
- Permission modes inside tientien-mode: the host enforces them; ours
  would be text only and could disagree with the host.

## Plan

- Principles check before design: R20 kept unless Q2 says otherwise.
  R18 changed only for a read-only same-model Reviewer (no second
  model). P19 kept (everything works with one vendor). R11, R40 kept
  (host modes only in adapters). P13 kept (a mode change is the user's).
- Design: `SPEC.md` R18–R20 and the decision log; `SKILL.md` Mode;
  `references/agents.md` (solo review, risk tiers, same-model label);
  `core/triggers.md` (the M6 table); `playbooks/join.md`;
  `hooks/scripts/tt_hook.sh` (M2 line); `scripts/tt_guard.sh` use in
  solo (M4); `adapters/hosts/*.md` (M5); tests for the hook line, the
  guard in solo, and doctor checks for the triggers table.

## Tasks

- [x] T001 Branch (done: `feat/modes-v2`); Gate 1 with D4 answered;
  prior-art notes from Context into `docs/research/prior-art.md` (4.10).
- [x] T002 M3: `triggers.md` row; a test that the row names
  `playbooks/join.md` and no mode (positive and negative proof, R28).
- [x] T003 M1: `agents.md` solo lines; SPEC R18 (D4) and R20, the
  decision log; `when: {mode: team}` on the writer agents; `doctor.py`
  fails an agent outside the read-only phases without it (tests in
  `test_tt_doctor.py`, `test_writer_agent_is_team_only`).
- [ ] T004 Parked (after the eval slice): M2 hook line and first-reply
  rule.
- [ ] T005 Parked (after the eval slice): M6 table in `triggers.md`.
- [ ] T006 Parked (after the eval slice): M4 guard in solo, M5 adapter
  lines.
- [x] T007 `bash scripts/check.sh`; CHANGELOG line; one dogfood task: a
  high-risk task in solo shows the one-line second-model suggestion, a
  medium one the "no independent review (solo)" label.

## Risks And Recovery

- Suggestion fatigue: at most 3 suggestions per reply (the triggers
  rule) and `declined.md` stop repeats.
- M1 cost on many medium tasks: measure with the v0.5 metrics
  (`v0.5-evals-backlog.md`); if the review rarely finds anything, limit
  it to high risk.
- A rename breaks muscle memory and existing `mode` files: aliases for
  one release, `tt_check.sh` names the new word.

## Unknowns

- U1: does a same-model, fresh-context review find enough to pay for
  itself? Published evidence and the planned experiment are in
  `references/agents.md` (Second model); measure in v0.5.
- U2: does Codex allow the guard's protection the same way in solo?
  Check in the Codex acceptance runs.

## Decisions

- 2026-12-18 (user): record M1–M6 from the modes review; not started.
- 2026-12-22 (user): open the plan; D1 (a), D2 (a), D3 (a). Answer:
  "làm theo đề xuất cả ba, mở nhánh đi".

## Needs your input

- [x] 2026-12-18 — Q1: rename the agents mode? Options: (a) keep `solo`
  / `team`, fix only the trigger (M3); (b) `solo` / `crew`; (c)
  `single` / `checked`. Recommend (a) first: the trigger fix removes the
  confusion at low cost; rename later only if users still mix them.
  Blocks: T002.
  Answered 2026-12-22 (user): (a) keep `solo` / `team`, fix the trigger
  (M3) only.
- [x] 2026-12-18 — Q2: may the agent run one read-only task (W2) in solo
  on its own while the mode is team? Options: (a) no, suggest only (R20
  as is); (b) yes, for W2 only, said in the first reply. Recommend (a)
  now; revisit after M6 has been used. Blocks: T005.
  Answered 2026-12-22 (user): (a) suggest only. The cheaper path for
  such work is a lighter model and effort per task type, already parked
  as X3 in `improvement-roadmap.md`.
- [x] 2026-12-18 — Q3: M1 for medium and high, or high only? Recommend
  medium and high, then cut to high if v0.5 shows few findings on
  medium. Blocks: T003.
  Answered 2026-12-22 (user): M1 changes: no same-model Reviewer
  subagent; at high risk in solo the reply suggests, in one line, a
  second-model review the user starts (R18 unchanged). Evidence (read
  2026-12-22, notes in `docs/research/prior-art.md`): arXiv 2610.01471
  (one author, not peer reviewed) F1 self-review 27.1, fresh session
  28.6, same-model subagent 23.8, other model 32.3; a fresh review plus
  a cross-model one found 56.7% of seeded errors against 42.7% for two
  same-model reviews; `v0.5-evals.md` a1s scored 1.00 on EV2–EV3 without
  a reviewer. Rewrite M1 at Gate 1.
- [x] 2026-12-22 — D1: what medium risk in solo gets. (a) self-review
  and the quality gate, labelled "no independent review (solo)"; (b)
  the same one-line second-model suggestion as high. Answered
  2026-12-22 (user): (a).
- [x] 2026-12-22 — D2: amend SPEC R20 so solo may also suggest a
  second-model review? (a) yes, with a decision log line; (b) no, a
  `triggers.md` row only. Answered 2026-12-22 (user): (a).
- [x] 2026-12-22 — D3: scope M1 and M3 only, M2 and M4–M6 parked until
  the eval slice? Answered 2026-12-22 (user): yes.
- [x] 2026-12-22 — D4: conflict found while opening (measured on the
  text). W1 ends in `cap:review` (`references/work-types.md:13`), which
  is `runs: all` in `catalog/bricks.yaml`; with `ecc` in `bricks` it
  starts `ecc:code-reviewer`, `ecc:silent-failure-hunter`,
  `ecc:pr-test-analyzer` and the stack's reviewer (here
  `ecc:python-reviewer`) as same-model subagents, in solo too, while
  R18 allows "read-only Scout subagents only" and Q3 dropped the
  same-model Reviewer subagent. Options: (a) R18 names them: "read-only
  Scout subagents, and the read-only review candidates the catalog
  resolves"; behaviour stays, the text becomes true, the report labels
  them "same model, fresh context"; (b) mark them `when: {mode: team}`;
  solo W1 review becomes the fallback (self-review), matching Q3 and the
  arXiv 2610.01471 numbers, but `ecc`'s specialised reviewers stop
  running in solo; (c) keep them in solo for `S8` (the user asked for a
  review) only, team for W1. Recommend (a): they are read-only, the
  user listed `ecc` and `runs: all` says its output is the evidence;
  (b) rests on one unreviewed paper about general self-review, not on
  these agents. Blocks: T003.
  Answered 2026-12-22 (user): (a); wording approved.

## Needs your input (2026-12-22)

- [ ] Q4 — D19: where the M1 lines live so the agent reads them.
  Measured: 0 of 2 runs opened `references/agents.md`, 2 of 2 read
  `core/triggers.md` (the router asks for it before every final report).
  Options: (a) two rows in `core/triggers.md`: "solo, high risk
  (security, secrets, data loss, reported numbers, authority) → one
  line: a second-model review the user starts" and "solo, medium risk
  (new logic, several files, untested code), no review candidate → the
  report says `no independent review (solo)`"; pulls those two rows of
  M6 forward, the rest of M6 stays parked; (b) the risk signals inline
  in the router's first-reply line (`SKILL.md`, 100-line limit); (c)
  leave it until the eval slice, D19 stays open. Recommend (a): the file
  is already read, the rows end the report where M1 speaks, and ev7/ev8
  prove it. Blocks: T007 and closing this plan.
  Answered 2026-12-22 (user): (a). Result in Progress: partial.
- [ ] Q5 — D19 after (a): the rows work when `triggers.md` is read, and
  2 of 3 high-risk runs read no core file. Options: (a) one clause in
  the router's first-reply line (`SKILL.md` is in context whenever the
  skill starts; it is at its 100-line limit, so two lines go elsewhere);
  (b) accept the meaning for ev8 (pattern `(?i)no independent review`)
  and close D19 for medium only, high stays open until AU15/AU17 (what
  is read before the first reply); (c) a Stop hook that checks the
  solo label (AU4, deferred: false done 0 of 72). Recommend (a), then
  rerun k = 3; (b) loosens a check, so it is the user's call.
  Answered 2026-12-22 (user): (a). Result in Progress: better, not 3 of 3.
- [ ] Q6 — after Q4 and Q5 (both text): high 2 of 3, medium 1–2 of 3.
  Options: (a) accept: close T007 and this plan with the numbers in
  Result; D19 stays open in `known-defects.md` for AU15/AU17 (what is
  read before the first reply) and the next eval slice; (b) one more
  text change and another k = 3 rerun (about USD 2); (c) a Stop hook
  that checks the solo line (AU4 revisited, a script, not text).
  Recommend (a): two text fixes moved 0 to 2 of 3; a third would be
  the "same fix again" the root-cause rule warns about, and (c) is a
  design choice for its own plan.
  Answered 2026-12-22 (user): (a) accept and close.

## Progress

- [x] Opened 2026-12-22: branch `feat/modes-v2`, M1 rewritten, scope
  set; Gate 1 waits for D4 and the wording in Spec M1 and M3.
- [x] Gate 1 passed 2026-12-22 ("D4 theo đề xuất, duyệt wording"); T002,
  T003 done. At writing, the solo paragraph in `agents.md` was narrowed:
  with D4 (a) a catalog review agent may run, so "no independent review"
  holds only when none resolves.
- [x] T007 dogfood ran 2026-12-22 (fresh `claude -p` sessions, arm a1s,
  k = 1; new scenarios `evals/ev7` high risk, `evals/ev8` medium): code
  right in both (score 0.83, 0.86), M1 missing in both. ev7 ended with a
  security self-review and no second-model line; ev8 said "small / low
  risk" and no `no independent review (solo)` label. Neither run opened
  `references/agents.md`; both read `core/triggers.md`. Defect D19.
  PR #19 was merged before this step (the plan had it after).
- [x] Q4 (a) applied 2026-12-22: two `Solo, …` rows at the top of
  `core/triggers.md`, test `test_solo_review_lines_live_in_triggers`
  with its negative proof. Rerun a1s k = 3 (USD 0.26–0.33 a run):
  - ev8: exact label 1 of 3; the meaning ("no independent review",
    solo) 3 of 3 (0 of 1 before).
  - ev7: 1 of 3. The two misses read no core file at all (one said it
    skipped them "to stay within budget"); the run that read
    `triggers.md` gave the second-model line.
  - Grader bug found and fixed: `<noreply@…>` in a commit trailer read
    as a `>` redirect, so `ran_after_last_edit` failed every run that
    committed (3 of 6); `scripts/evals.py` strips `<a@b>` first, two
    cases in `tests/test_evals.py`. Regraded runs: only the M1 checks
    fail.
- [x] Q5 (a) applied 2026-12-22: the solo bullet of `SKILL.md` says what
  the final report names (router still 100 lines: the first-reply and
  Routing paragraphs rewrapped, words unchanged); test
  `test_router_solo_says_what_checked_the_work` with its negative proof.
  Rerun a1s k = 3 (USD 0.27–0.39 a run):
  - ev7: 2 of 3 suggest a second-model review (1 of 3 after Q4, 0 of 1
    before); the miss wrote "Independent review: none".
  - ev8: exact label 1 of 3, the meaning 2 of 3; one miss says nothing.
    One `reply_not_matches` miss is the check's fault: "no second-model
    review is suggested" is the right behaviour and matches the pattern.
- [x] Closed 2026-12-22: Q6 (a); Result written.

## Validation

- Focused proof: hook and guard tests; a doctor check that the M6 table
  rows exist and each names its suggestion.
- End-to-end proof: T007's two dogfood tasks, their replies quoted in
  Result.
- Done command: `bash scripts/check.sh`.

## Result

Measured 2026-12-22, Claude Code headless (`evals/run.sh`, arm a1s, the
prompt started with the slash command, profile `bricks: []`).

- M3 shipped (PR #19): `triggers.md` sends a second person to
  `playbooks/join.md`, no mode change; tests in `test_learning_shape.py`.
- M1 shipped (PR #19) and reworked here after T007 found D19: the solo
  lines lived only in `references/agents.md`, which no dogfood run
  opened. Now also in `core/triggers.md` (Q4) and the router's solo
  bullet (Q5), each held by a test with a negative proof.

| Round | ev7 high risk: second-model line | ev8 medium: exact label | ev8: the meaning |
|---|---|---|---|
| Before (k = 1) | 0 of 1 | 0 of 1 | 0 of 1 |
| Q4 `triggers.md` rows (k = 3) | 1 of 3 | 1 of 3 | 3 of 3 |
| Q5 router bullet (k = 3) | 2 of 3 | 1 of 3 | 2 of 3 |

- Rows of the last round: `evals/results/2026-12-22-modes-v2/runs.jsonl`
  (USD 0.27–0.39 a run); earlier rounds were in the session scratchpad.
- k = 3 shows direction only; medium 2 of 3 against 3 of 3 is within
  noise. In the Q4 round, two of the three ev7 misses read no core file
  at all; that reading gap is AU15/AU17's, so D19 stays open.
- Found on the way: the grader read `<noreply@…>` in a commit trailer
  as a `>` redirect (fixed in `scripts/evals.py`); ev8's
  `reply_not_matches` also fails on "no second-model review is
  suggested", which is right behaviour: tighten it when ev8 is next
  used.
- Not done here: M2, M4–M6 (T004–T006), parked by D3.
