# Tasks: review and check

`S/` is `skills/tientien-mode/`. `needs` names the task that has to be done before; after the dash stands how to see that a task is done.

## Phase 1: Before any text

- [x] T001 Consistency check, in the [plan](../../plans/completed/review-and-check.md); the user's yes in `docs/decisions/log.md`
- [x] T002 Cases, criteria and facts in `evals/own-skills/` (`review-work`, `review-work-sound`, `fact-check`, `fact-check-project`, `yardstick-cloud`,
  `yardstick-data`, `yardstick-small`), the limit in `run.py` — `run.py --check` is ok for both sides
- [x] T003 needs T002: the runs without — rows in the results folder
- [x] T004 Tests that fail: `tests/test_review_and_check.py`, the lists of skills

## Phase 2: US4 and US3, the repairs

- [x] T005 [US4] needs T004: repairs 1 to 9 and "Not for" in the descriptions — their tests are green
- [x] T006 [US3] needs T004: R62, `S/references/yardstick.md` and the files the plan names — their tests are green

## Phase 3: US1 and US2, the skills

- [x] T007 [US1] needs T006: R61, S8, `skills/review-work/`, `S/roles/reviewer.md`
- [x] T008 [US2] needs T003: `skills/fact-check/`

## Phase 4: Proof

- [x] T009 needs T007, T008: the runs with, judging, pairs, requests that start a skill — results in the plan
- [x] T010 needs T009: a review by a fresh agent, repairs — no open high or medium finding
- [x] T011 needs T010: README, CHANGELOG, GLOSSARY, prior art, report in `docs/reports/` — the done command is green

## Phase 5: Part 2, before any text

- [x] T012 The user's word in `docs/decisions/log.md`; consistency check, in the plan; how others judge such work, in `docs/research/prior-art.md`
- [x] T013 Cases, criteria and facts in `evals/own-skills/` (`challenge-plan`, `challenge-plan-sound`, `red-team`, `recover-task`, `postmortem`,
  `capture-knowledge`, `evaluate-skill`) — each planted fault was seen by running the project
- [x] T014 needs T013: three runs without each — rows in the results folder

## Phase 6: The six skills

- [x] T015 [US5] [US6] [US7] [US8] [US9] [US10] needs T013: R61, the six folders under `skills/`, the steps that lead to them, tests — `tests/test_review_and_check.py` is green

## Phase 7: Proof

- [x] T016 needs T014, T015: three runs with each, judging, pairs, a second round where one lost — results in the plan; the requests that start a skill are written, not run (the user's limit)
- [x] T017 needs T016: a review by a fresh agent, repairs — no open high or medium finding
- [x] T018 needs T017: README, CHANGELOG, GLOSSARY, prior art, report in `docs/reports/` — the done command is green

## Trace

| Story or requirement | Tasks |
|---|---|
| US1, FR-001, FR-002 | T002, T007, T009 |
| US2, FR-001, FR-002 | T002, T008, T009 |
| US3, FR-003, FR-004, SC-002 | T002, T006, T009 |
| US4 | T004, T005 |
| FR-005, SC-001, SC-003 | T003, T009 |
| US5 to US10, FR-006 to FR-009 | T013 to T017 |
| SC-004 | T016 |
