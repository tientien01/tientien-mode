# Tasks: nine skills, waves 1 to 4

Format: `- [ ] T001 [P] [US1] description with file path`. `[P]` marks tasks that share no file with
another open one. `S/` is `skills/tientien-mode/`. Tests come first and are seen failing.
Waves 2 to 4 (T016 on) belong to [own-skills-2](../../plans/active/own-skills-2.md) and wait for its Gate 1.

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
- [x] T013 Independent review on this host and by the second model; repair what is proved.
- [x] T015 [US2] The report of wave 1 in `docs/reports/`, checked by `tt_report.sh`; stop for the
  user's own try.

## Phase 5: wave 2, ask and decide

- [x] T016 Consistency check of spec, plan, tasks and authority; the user's yes and the approved text in
  `docs/decisions/log.md`.
- [x] T017 Trial runner for a skill against none: `evals/replies/run.py` takes the base commit, the budget and
  cases from a folder per wave; cases, questions and keys for wave 2 in `evals/own-skills/`.
- [x] T018 [P] Licenses checked; notes in `docs/research/prior-art.md`.
- [x] T019 [US3] Runs without; R60 in `docs/spec/onboarding.md`; `skills/rephrase/SKILL.md`; runs with.
- [x] T020 [US4] Runs without; R56 in `docs/spec/spec-flow.md`; `skills/research-decision/SKILL.md`,
  `S/templates/decision.md`, `S/core/triggers.md`, `S/fallbacks/decide/FALLBACK.md`; runs with.
- [x] T021 [US5] Runs without; `skills/help/SKILL.md`; runs with.
- [x] T022 [US6] Tests first (`tests/test_gen_roles.py`, `tests/test_tt_check.py`): thinking level in the Claude
  file, `max`, the note on an old date. Then `S/scripts/gen_roles.sh`, `S/scripts/tt_check.sh`,
  `S/references/profile.md`.
- [x] T023 [US6] Runs without; R57 in `docs/spec/hosts.md`; `skills/choose-model/SKILL.md`; runs with.
- [x] T024 Register the four: `skills/.codex-plugin/plugin.json`, `S/adapters/hosts/codex.md`, `README.md`,
  `GLOSSARY.md`, `CHANGELOG.md`, `SPEC.md` index, `tests/test_codex_plugin.py`, `tests/test_install.py`.
- [x] T025 Reviews, repairs, report of wave 2 in `docs/reports/`.

Checkpoint: each skill has its trial result; the done command is green; the report passes `tt_report.sh`.

## Phase 6: wave 3, prove

- [x] T026 Cases, questions and keys for wave 3 in `evals/own-skills/`.
- [x] T027 [US9] R59 in `docs/spec/work-types.md`; `S/core/principles.md` (numbers),
  `S/fallbacks/implement/FALLBACK.md` (tests), `S/fallbacks/document/FALLBACK.md` (reader), with a test.
- [x] T028 [US7] Runs without; `skills/write-agents-md/SKILL.md`; runs with.
- [x] T029 [US8] Runs without; `skills/make-verifier/SKILL.md`, `S/fallbacks/verify/FALLBACK.md`; runs with.
- [x] T030 Register the two, in the files of T024.
- [x] T031 Reviews, repairs, report of wave 3 in `docs/reports/`.

Checkpoint: as in phase 5.

## Phase 7: wave 4, improve

- [x] T032 Made-up sessions, cases, questions and keys for wave 4 in `evals/own-skills/`.
- [x] T033 [US10] Runs without; R58 in `docs/spec/harness.md`, since this skill reads sessions too;
  `skills/improve-skill/SKILL.md`; runs with.
- [x] T034 [US11] Runs without; `skills/review-workflow/SKILL.md`; runs with.
- [x] T035 Register the two, in the files of T024.
- [x] T036 [P] FR-005: a test that the five skills only a person starts say so for both hosts
  (`tests/test_own_skills.py`).
- [ ] T037 One try by hand on Codex, if it is available: `$rephrase` and one skill only a person starts.
- [x] T038 Reviews, a security review, repairs, report of wave 4 in `docs/reports/`; the plan's Result.

Checkpoint: as in phase 5; SC-003 (12 skills).

## Phase 8: `work-like-me` (proposed, waits for Gate 1 of its plan)

- [ ] T039 [US12] Consistency check of spec, plan, tasks and authority; the user's yes and the approved text in
  `docs/decisions/log.md`.
- [ ] T040 [US12] Try by hand: does the host load a git-excluded file of `.claude/rules/` beside `AGENTS.md`; open the
  Codex page. Then the private place in `S/adapters/hosts/claude-code.md` and `codex.md`.
- [ ] T041 [US12] Made-up sessions, requests, criteria and key of both trials in `evals/own-skills/`, the limit in `run.py`;
  runs without.
- [ ] T042 [US12] R61 in `docs/spec/harness.md`, the index of `SPEC.md`, `AGENTS.md`; SC-003 says 13.
- [ ] T043 [US12] Tests first, red: `tests/test_own_skills.py` (person only, 13 skills), `tests/test_codex_plugin.py`.
- [ ] T044 [US12] `skills/work-like-me/SKILL.md`, `agents/openai.yaml`, `skills/.codex-plugin/plugin.json`; green.
- [ ] T045 [US12] Trial 1 with, then trial 2; one repair and one more round at most.
- [ ] T046 [P] [US12] `README.md`, `CHANGELOG.md`, `docs/research/prior-art.md`; one line in `skills/review-workflow/SKILL.md` that
  says which of the two serves which question.
- [ ] T047 [US12] Security review by a fresh agent, repairs, report in `docs/reports/`, the user's own try; the plan's Result.

Checkpoint: both trials meet the plan's measure; the done command is green.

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
| US3 to US6 | T016 to T025 |
| US7 to US9 | T026 to T031 |
| US10, US11 | T032 to T038 |
| FR-005 | T023, T034, T036 |
| US12 | T039 to T047 |
