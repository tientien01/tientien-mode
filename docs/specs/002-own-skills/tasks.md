# Tasks: nine skills, wave 1

Format: `- [ ] T001 [P] [US1] description with file path`. `[P]` marks tasks that share no file with
another open one. `S/` is `skills/tientien-mode/`. Tests come first and are seen failing.
Waves 2 to 4 get their tasks with their own plans.

## Phase 1: Setup

- [x] T000 Consistency check of spec, plan, tasks and `SPEC.md` (`S/fallbacks/analyze/FALLBACK.md`);
  findings go to the user before the first edit.
- [x] T001 Log the user's yes and the approved text in `docs/decisions/log.md`.
- [x] T002 [P] Write the trial cases and their questions with answers, before any skill text:
  `evals/replies/` (ev24, ev25 and the runner that compares two texts), `evals/ev26/`.

## Phase 2: US1, replies a person can follow

- [x] T003a [US1] The approved text of `SPEC.md` 2, P10, 5.3, 9 and of R3, R21, R23, R37 in
  `docs/spec/{routing,onboarding,hosts}.md`, with their lines in `GLOSSARY.md`. R22, R41 and R50 wait
  for phase 3.
- [x] T003 [US1] Tests: the rule is in the core and asks for each part; no file under `skills/` reads
  the level; an old profile gets one note and passes (`tests/test_clear_replies.py`,
  `tests/test_personal_profile.py`, `tests/test_profile_minimal.py`, `tests/test_size_tier.py`).
- [x] T004 [US1] The rule in `S/core/principles.md`; the line in `S/SKILL.md`, still at most 100 lines.
- [x] T005 [US1] Remove the level: `S/scripts/tt_check.sh`, `S/hooks/scripts/tt_hook.sh`,
  `S/references/profile.md`, `S/playbooks/join.md`, `skills/milestone-report/SKILL.md`,
  `.tientien/profile.yaml`.
- [x] T006 [US1] `skills/explain/SKILL.md`; `S/fallbacks/explain/FALLBACK.md` points to it and keeps
  its `## Done check`; register it in `skills/.codex-plugin/plugin.json`,
  `S/adapters/hosts/codex.md`, `tests/test_codex_plugin.py`, `tests/test_install.py`.
- [x] T007 [US1] Plans for people and agents: `S/templates/plan.md`, `S/fallbacks/plan/FALLBACK.md`,
  the Gate 1 message in `S/core/autonomy.md`.

- [x] T014 [US1] Trials ev24 and ev25 on the uncommitted text; results in the plan; the user reads one
  pair of each. A lost trial: repair once and try again. `explain` lost twice is taken out, its
  `SPEC.md` text too; the reply rule lost twice stops the work for the user's decision.

Checkpoint: the trials are won; the tests of T003 pass; the done command is green; commit.

## Phase 3: US2, notes during the work and a report after it

- [x] T008a [US2] The approved text of R22, R41 and R50 in `docs/spec/{onboarding,spec-flow}.md`, with
  their lines in `GLOSSARY.md`.
- [x] T008 [US2] Tests: a plan with `Discoveries` still gets its next phase named
  (`tests/test_session_state_hook.py`); the template lists it (`tests/test_size_tier.py`); the old folder
  and a moved report still work (`tests/test_tt_report.py`, `tests/test_milestone_contract.py`).
- [x] T009 [US2] `Discoveries`: `S/templates/plan.md`, `S/hooks/scripts/tt_hook.sh`,
  `S/core/autonomy.md`, `S/fallbacks/implement/FALLBACK.md`.
- [x] T010 [US2] Rename with `git mv`: `skills/milestone-report/` to `skills/work-report/`,
  `S/templates/milestone-report.md` to `S/templates/work-report.md`, `docs/milestones/` to
  `docs/reports/`; then every live reference and the links in completed plans.
- [x] T011 [US2] The old folder rule in `S/fallbacks/finish/FALLBACK.md`, `S/playbooks/next.md` and
  `S/playbooks/milestone-ship.md`; `scripts/install.sh --force` replaces an old `milestone-report` that is
  ours, and only names one that is not (`tests/test_install.py`).

- [x] T011a [US2] Trial ev26: a new session uses what `Discoveries` holds.

Checkpoint: ev26 passes; the tests of T008 pass; the done command is green; commit.

## Phase 4: Proof and polish

- [x] T012 Research notes: `docs/research/prior-art.md`; `README.md`, `AGENTS.md`,
  `CHANGELOG.md`.
- [ ] T013 Independent review on this host and by the second model; repair what is proved.
- [ ] T015 [US2] The report of wave 1 in `docs/reports/`, checked by `tt_report.sh`; stop for the
  user's own try.

## Trace

| Story or requirement | Tasks |
|---|---|
| US1, FR-002 | T003a to T007, T014 |
| US2 | T008a to T011a, T015 |
| FR-001 | T006, T013 |
| FR-003 | T012 |
| FR-004, SC-001 | T002, T014 |
| FR-006 | T003, T005, T008, T011 |
| FR-007, SC-002 | T015 |
| FR-005, US3 to US11 | waves 2 to 4 |
