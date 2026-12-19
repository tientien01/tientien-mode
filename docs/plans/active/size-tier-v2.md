# Execution Plan: size tier v2 (scope signals, artifacts by signal, lean plan file)

Date: 2026-12-19

## Status

Active — approved in direction 2026-12-19 (user), not started; wave 2
of `improvement-roadmap.md` (AU7, AU8, AU15). Touches `SPEC.md`
(R30, R41, R50), so Gate 1 when it opens. Size: large under the current
R30 (authority file; about 10 files); this plan is the change that would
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
- Measured check of Z1: re-tier the plans in `docs/plans/active/`.
  Baseline 2026-12-19 (measured, `grep Size`): 6 of 7 dated plans say
  large, most of them for the authority signal alone;
  `core-text-fixes.md` says "medium by file count, large by the authority
  signal". Prediction (guess): at most 3 stay large.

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
- Files (inferred, about 10): `SPEC.md`, `references/agents.md`,
  `core/autonomy.md`, `templates/plan.md`, `fallbacks/plan/SKILL.md`,
  `fallbacks/specify/SKILL.md`, `fallbacks/session/SKILL.md` (resume
  check), `GLOSSARY.md`, `docs/decisions/log.md`, `CHANGELOG.md`, a new
  test.

## Tasks

- [ ] T001 Branch from the default branch.
- [ ] T002 `docs/research/prior-art.md`: the 2026-12-19 reading above,
  with dates and the verified/unverified label per source.
- [ ] T003 Test first (R28, positive and negative proof):
  `tests/test_size_tier.py` checks that SPEC R30 and the Size tiers table
  in `references/agents.md` name the same large signals, and that neither
  names authority or security-sensitive as a size signal, and that both
  define small the same way (Z4); it fails on today's text and on a copy
  with the signal put back.
- [ ] T004 Z1: SPEC R30, `references/agents.md` Size tiers, Gate 1 line in
  `core/autonomy.md` per Q1; decision log entry; GLOSSARY line for "size
  tier" ("by scope").
- [ ] T005 Z2: SPEC R41 (artifact triggers), `fallbacks/plan/SKILL.md`
  and `fallbacks/specify/SKILL.md` name the triggers.
- [ ] T006 Z3: SPEC R41 and R50 (template sections), `templates/plan.md`
  per Q3, `fallbacks/session/SKILL.md` resume reads Progress; a test that
  the template's always-present sections exist.
- [ ] T007 Re-tier the active plans (measured check of Z1); record the
  count against the baseline in Progress, and change no plan's Size
  without the user (a milestone's size is never lowered silently).
- [ ] T008 Behavior check on Claude Code (local, P15): one throwaway
  repo, task "fix one sentence in the authority file" → no spec folder,
  Gate 1 shown; task "resume a plan with no Spec section" → specify runs,
  not implement. Two runs each, transcript lines pasted.
- [ ] T009 `bash scripts/check.sh`; CHANGELOG line.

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

## Needs your input

- [ ] 2026-12-19 — Q1: security-sensitive work leaves the size tier; how
  does it keep Gate 1? Options: (a) Gate 1 also when the change touches a
  security-sensitive area; (b) Gate 1 whenever the risk tier is high
  (adds reported numbers too); (c) keep security as a large size signal.
  Recommend (a): the narrowest rule that keeps today's gate. Blocks: T004.
- [ ] 2026-12-19 — Q2: does "new user-facing dependency" stay a large
  signal? Options: (a) keep; (b) move it to the research trigger (Z2) and
  risk medium. Recommend (a): no active plan is large for this signal
  (inferred from their Status lines), so it does not inflate the tier.
  Blocks: T004.
- [ ] 2026-12-19 — Q3: plan template shape. Options: (a) keep every
  heading with a line "delete sections left empty"; (b) the template
  holds only the always-present sections plus a list of optional ones and
  the phase that adds each. Recommend (b): H4 showed headings invite
  filling. Blocks: T006.
- [ ] 2026-12-19 — Q4: Z5 here or in `catalog-v2.md` C10 (review gated
  by risk)? Options: (a) here: small and low risk run fallbacks only
  unless the user names a brick, and `runs: all` follows the risk tier
  (low none, medium one, high all); (b) leave it to C10, which covers
  review only. Recommend (a): the clash is in the size rule itself, and
  GSD's `fast` ("no subagents, no planning overhead") shows the shape.
  Blocks: T004.

## Progress

- [ ] Gate 1 when the user opens this plan.

## Validation

- Focused proof: `tests/test_size_tier.py` fails before T004, passes after.
- End-to-end proof: T008 transcripts.
- Done command: `bash scripts/check.sh`.

## Result

Written before the plan moves to the completed folder.
