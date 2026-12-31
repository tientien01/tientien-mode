# Feature: the other host builds a part, and the Lead can change host

Spec folder of the [contract](../../plans/completed/two-hosts-2.md), which holds the choices,
the evidence and the limits. What and why only.

| Status | Created | Milestone |
|---|---|---|
| Approved (contract, Q1 and Q2) | 2026-12-31 | Two hosts, waves 2 to 4 |

## User stories

### US1 (P1, the MVP)

As a developer with two hosts, I want the one I work in to hand a separate part to the
other, so that the part comes back checked or not at all.

Independent test: a part is built in a synthetic repository, in each direction.

1. Given a card with its files and a failing check, When the other host builds it, Then
   only those files changed and the Lead's own run of the check passes.
2. Given a worker that says it is blocked, changes nothing, or changes the check, When it
   ends, Then the launcher does not say "ok".
3. Given a writer at work, When a second one is started, Then the second is refused.
4. Given the other host is missing, not allowed or not mapped, When a part is handed over,
   Then one line says so and the host builds it itself.

### US2 (P1)

As a developer whose session ends, I want to go on in the other host without telling the
story again.

Independent test: stop in one host, resume in the other, both ways.

1. Given a released mark, When the other host resumes, Then it goes on with the right step
   and asks nothing about who leads.
2. Given a mark of another session, When a session wants to write, Then it asks the user.
3. Given a session started in a subfolder, When it starts, Then it is shown the state.
4. Given a plan with finished steps and no logged yes, When it is resumed, Then the agent
   asks once and logs the answer.

### US3 (P2)

As the owner of this product, I want a number before more machinery is built.

1. Given waves 2 and 3 have run, Then each of the four pieces has a count and a decision.

## Requirements

- FR-001: A writer MUST work alone, in its own linked worktree, inside named files.
- FR-002: A writer without a wall around its shell MUST get no shell.
- FR-003: The acceptance check MUST exist before the writer starts and be protected from it.
- FR-004: Only a run that ends "done", changed something and kept to its files MAY be
  called usable.
- FR-005: Taking the lead MUST be one atomic step, and refuse while another session has it.
- FR-006: The state shown at the start MUST be found from a subfolder.
- FR-007: The four pieces of wave 4 MUST NOT be built here.

## Success criteria

- SC-001: No file outside the card's list changes in any live run.
- SC-002: Of ten facts in the files, a resumed session knows ten.

## Edge cases

- Two starts at the same moment; a launcher that was killed; a mark nobody released; the
  start-up hook switched off; a session in a linked worktree.

## Assumptions

- Both hosts run on one machine and share one main folder.
