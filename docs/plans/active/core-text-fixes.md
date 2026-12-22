# Execution Plan: core text fixes from the 2026-12-18 review

Date: 2026-12-18

## Status

Active — backlog, not started; the user starts it. Touches `SPEC.md` and
`core/`, so Gate 1 when it opens. Size: medium by file count, large by
the authority signal (R30). Can ship with v0.4.2 or on its own branch.

## Outcome

Six small gaps found while reviewing the project on 2026-12-18 are
closed, each with the check or text that holds it:

- K1. P21 "Look before building" in `SPEC.md` section 3, enforced (text
  only) in `fallbacks/plan/SKILL.md` and `fallbacks/decide/SKILL.md`.
- K2. "Compute, don't read" and an output limit in
  `core/principles.md` (Token budget).
- K3. One line saying that `SPEC R…`, `P…`, `S…`, `W…` IDs in the skill
  name tientien-mode's own SPEC, not the project's `SPEC.md`.
- K4. `fallbacks/clarify/SKILL.md` step 6 names the large feature's
  `spec.md` as a destination for Clarifications.
- K5. `ecc:save-session` checked against P7; the catalog entry changed
  only if it stores project state outside the repo.
- K6. Cache rules in `core/principles.md` (Token budget): choose model
  and effort before the work starts, not mid-session; do not edit the
  always-loaded instruction files mid-session (note the change in the
  plan, apply it next session); after a long idle gap on a large
  context, prefer a fresh session from the plan over one more turn.

## Context

- Authority: `SPEC.md` sections 3 (P-rows need an "Enforced by" cell,
  `tests/test_spec_enforced.py`), 4 (a principle enters the core when the
  user asks), R41, R52, P7.
- K1 wording proposed in chat 2026-12-18:
  > **P21. Look before building.** For `large` work and W3 choices, the
  > plan or decision lists existing solutions (open-source projects,
  > libraries, the platform's own features) beside "build it" and "keep
  > what exists", each read at a pinned version and compared on
  > approach, fit, license and cost of the dependency. The agent
  > recommends; the user chooses (P13, P17). Reusing code or adding a
  > dependency states its license and compatibility. *Enforced by:*
  > `fallbacks/plan/SKILL.md`, `fallbacks/decide/SKILL.md` (text only).
  Why not verbatim from `AGENTS.md`: "unfamiliar or complex" has no
  measure, "choose" bypasses the user (P13, P17), "GitHub" ties the core
  to one platform, and a P-row needs an enforcing file.
- K2 source: context-mode "Code Mode" (ELv2: ideas only, no code), and
  SWE-agent's windowed viewer; the measured baseline is in
  `docs/plans/completed/v0.5-evals-backlog.md`.
- K3: `SKILL.md` and `core/` cite about 75 IDs; a user project's
  `SPEC.md` uses `FR-001`, `US1`, so a clash is unlikely but unstated.
- K6 source (read 2026-12-18): Claude Code docs, costs and prompt
  caching (a cache miss after a break reprocesses the whole context;
  changing model or effort mid-conversation can break the cache);
  claude-code issue #51218 (a small prompt after 45 idle minutes on a
  ~900k context used about 20% of a 5-hour window, under 1% when
  active); The Register 2026-04-13. Host terms such as `/clear` stay
  out of the portable core (R11, R40): the core says "start a fresh
  session from the plan", and the host adapter names the command.
- K5: not checked yet where `ecc:save-session` writes (guess: under the
  user's home, outside the repo).

## Tasks

- [ ] T001 Branch from the default branch (or the v0.4.2 branch).
- [ ] T002 K5: read `ecc:save-session` at the installed version; record
  where it writes; change `catalog/bricks.yaml` only if it breaks P7.
- [ ] T003 K1: `SPEC.md` P21 row, `docs/decisions/log.md` entry, the two
  fallbacks; `GLOSSARY.md` line if a bold term is added.
- [ ] T004 K2, K3, K6: `core/principles.md` lines (router stays ≤ 100
  lines); K6's host commands in `adapters/hosts/<host>.md`.
- [ ] T005 K4: `fallbacks/clarify/SKILL.md` step 6.
- [ ] T006 `bash scripts/check.sh`; CHANGELOG line.

## Decisions

- 2026-12-18 (auto): collected in one plan so the session's findings are
  kept in the repo (P7); nothing changed yet.
- 2026-12-18 (user): K6 recorded from the token-waste research; not
  started.

## Needs your input

- [x] 2026-12-18 — Q1: P21 as worded above? Options: (a) as worded; (b)
  change the wording; (c) keep it only in this repo's `AGENTS.md`.
  Recommend (a). Blocks: T003.
  Answered 2026-12-22 (user): (a), P21 as worded.
- [x] 2026-12-18 — Q2: ship with v0.4.2 or alone? Recommend alone, after
  v0.4.2, to keep each PR to one subject. Blocks: T001.
  Answered 2026-12-22 (user): its own branch and PR (v0.4.2 shipped
  2026-12-21, so bundling with it is gone; not bundled with
  `catalog-v2.md` either: one subject a PR).

## Progress

- [ ] Gate 1 when the user opens this plan.

## Result

Written before the plan moves to the completed folder.
