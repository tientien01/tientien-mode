# Execution Plan: modes v2 — independent checks in solo, honest team, switch suggestions both ways

Date: 2026-12-18

## Status

Active — backlog, not started; the user starts it. Touches `SPEC.md`
R18–R20, the router (`SKILL.md` Mode), `references/agents.md` and
`core/triggers.md`, so Gate 1 when it opens. Size: large (authority file).

## Outcome

- M1. In solo, medium and high risk work gets one read-only review in a
  fresh context, labelled "not cross-model checked".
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

- **M1 — independent review in solo.**
  - Medium and high risk in solo: one read-only Reviewer subagent in a
    fresh context on the same model, findings only, labelled "not
    cross-model checked" (the label `agents.md` already uses when a
    vendor is out of quota).
  - SPEC R18 changes from "read-only Scout subagents only" to "read-only
    Scout and Reviewer subagents"; still no second model unless the user
    starts it.
  - Cost: one subagent reading one diff per medium or high task.
- **M2 — say when checks share the Builder's model.**
  - At the first reply of a team task, and in the session-state hook,
    name the checking roles whose runtime equals the Builder's: "Reviewer:
    same model, fresh context". Read from `roles` (or the local layer of
    `profile-v2.md` P2).
- **M3 — separate people from agents.**
  - `triggers.md`: "a second person committing" suggests
    `playbooks/join.md` only.
  - Naming: options to decide at Gate 1, for example keep `solo` /
    `team`, or `solo` / `crew`, or `single` / `checked`. A rename keeps
    the old words as aliases for one release and adds a `tt_check.sh`
    upgrade line.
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

- [ ] T001 Branch; Gate 1 with Q1–Q3 answered; prior-art notes.
- [ ] T002 M3: `triggers.md` row; rename if Q1 says so, with aliases and
  the `tt_check.sh` upgrade line; `GLOSSARY.md`.
- [ ] T003 M1, M4: SPEC R18, `agents.md`; guard tests in solo (a
  Builder edit to a protected test fails; an edit elsewhere passes).
- [ ] T004 M2: hook line and first-reply rule; tests with all-same and
  mixed `roles`.
- [ ] T005 M6: the table in `triggers.md` with `declined.md`; `SKILL.md`
  pointer (router stays ≤ 100 lines).
- [ ] T006 M5: adapter lines (Claude Code, Codex).
- [ ] T007 `bash scripts/check.sh`; CHANGELOG line; one dogfood task per
  direction (solo → team suggested on a high-risk task; team → solo on a
  W2 question).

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

## Progress

- [ ] Gate 1 when the user opens this plan.

## Validation

- Focused proof: hook and guard tests; a doctor check that the M6 table
  rows exist and each names its suggestion.
- End-to-end proof: T007's two dogfood tasks, their replies quoted in
  Result.
- Done command: `bash scripts/check.sh`.

## Result

Written before the plan moves to the completed folder.
