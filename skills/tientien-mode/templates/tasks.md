# Tasks: <feature name>

Spec folder `<specs>/<NNN-short-name>/` (SPEC R43, large work). Format:
`- [ ] T001 [P] [US1] description with file path — how to see that it is done`; a task that
waits for another one: `needs T003` after the labels. `[P]` only for tasks
on different files with no dependency on an open task; `[US<n>]` only in
a story phase. Mark `[X]` when done.

## Phase 1: Setup

- [ ] T001 description with file path — how to see that it is done

## Phase 2: Foundational

Blocks every story; nothing in a story phase starts before it is done.

- [ ] T002 description with file path

## Phase 3: US1 (P1, the MVP)

- [ ] T003 [P] [US1] test for <scenario 1> in <test file> — it fails for the right reason
- [ ] T004 [US1] needs T003: description with file path — the test of T003 passes

Checkpoint: US1 passes its independent test; the done command is green.

## Phase 4: US2 (P2)

- [ ] T005 [US2] description with file path

Checkpoint: US2 passes its independent test; the done command is green.

## Phase N: Polish

- [ ] T0NN description with file path

## Trace

| Requirement or story | Tasks |
|---|---|
| FR-001 | T004 |
| US1 | T003, T004 |
