---
name: tasks
description: Break a plan into numbered tasks by phase - setup, foundational, one phase per user story in priority order with a checkpoint, polish - each tracing to a story or requirement. Use after plan for medium or large work.
---

# Tasks (SPEC R43)

Input: the spec and the plan.

1. Where it goes: medium, a `## Tasks` section added to the plan; large, `tasks.md` in the
   spec folder from `templates/tasks.md`.
2. Format, one line each: `- [ ] T001 [P] [US1] description with file
   path — how to see that it is done`. A task that waits for another one says so after the
   labels: `needs T003`. Numbers run in order across phases.
3. Phases: Setup; Foundational (blocks every story); one phase per user
   story in priority order (P1 first), ending in a checkpoint where that
   story passes its independent test; Polish.
4. Tests first: a story with acceptance scenarios gets its test tasks
   before its implementation tasks.
5. `[P]` only for a task on files no other open task in the phase
   touches, with no dependency on one; `[US<n>]` only inside a story
   phase.
6. Trace both ways: every FR and story has a task; every task names the
   story or requirement it serves (the Trace table in large work).

## Done check

Every task has an ID, a file path, a phase and a sign that it is done; what it waits for is named; every story phase ends in a
checkpoint; no `[P]` pair shares a file; nothing in the spec is without a
task and no task is without a source.
