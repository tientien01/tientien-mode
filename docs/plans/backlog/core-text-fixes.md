# Execution Plan: core text fixes from the 2026-12-18 review

Date: 2026-12-18

## Status

Blocked — K3, K4, K5 done 2026-12-22. K2 dropped under roadmap Q-V.
K1 and K6 await eval evidence and a separate Gate 1 on their own branch
(Q2). Large by the authority signal (R30).

## Outcome

The original six findings and their disposition follow.

- K1. P21 "Look before building" in `SPEC.md` section 3, enforced (text
  only) in `fallbacks/plan/FALLBACK.md` and `fallbacks/decide/FALLBACK.md`.
- K2 (dropped 2026-12-28, roadmap Q-V). "Compute, don't read" and an output limit in
  `core/principles.md` (Token budget).
- K3. One line saying that `SPEC R…`, `P…`, `S…`, `W…` IDs in the skill
  name tientien-mode's own SPEC, not the project's `SPEC.md`.
- K4. `fallbacks/clarify/FALLBACK.md` step 6 names the large feature's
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
  > `fallbacks/plan/FALLBACK.md`, `fallbacks/decide/FALLBACK.md` (text only).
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
- K5 (measured 2026-12-22, ECC 4adeee6 in the plugin cache,
  `commands/save-session.md` and `resume-session.md`): save writes
  `~/.claude/session-data/YYYY-MM-DD-<id>-session.tmp`; resume reads the
  newest file there (legacy `~/.claude/sessions/`). Outside the repo, so
  it breaks P7 (roadmap AU19).

## Tasks

- [x] T001 Branch `fix/core-text-fixes` (on `chore/after-pr16`, which
  only untracks a personal log and refreshes two Next lines).
- [x] T002 K5: read `ecc:save-session` at the installed version; record
  where it writes; change `catalog/bricks.yaml` only if it breaks P7.
  It does: both ECC `session` candidates removed; `doctor.py`
  `session_problems` with a positive and a negative test (R28).
- [ ] T003 K1: `SPEC.md` P21 row, `docs/decisions/log.md` entry, the two
  fallbacks; `GLOSSARY.md` line if a bold term is added.
- [ ] T004 K6 (K3 done, K2 dropped): `core/principles.md` lines (router stays ≤ 100
  lines); K6's host commands in `adapters/hosts/<host>.md`.
- [x] T005 K4: `fallbacks/clarify/FALLBACK.md` step 6.
- [x] K3 alone of T004 (2026-12-22): one line in `core/principles.md`.
  K6 stays in T004, K1 in T003: they add rules, so after the
  evals (roadmap priority step 6).
- [x] T006 `bash scripts/check.sh`; CHANGELOG line (2026-12-22, local:
  383 passed, `tt-doctor: ok`).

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

- [x] Gate 1 (user, 2026-12-22): "ok làm dọn dẹp rồi core-text-fixes
  luôn đi", on the proposed scope K3, K4, K5 (AU19) only.
- [ ] Next: check whether evals show missed prior art (K1) or wasted
  context (K6). If neither is measured, retain the hold. X3 owns model
  tier experiments. Handoff tests do not approve cache or model rules.

## Result

Written before the plan moves to the completed folder.
