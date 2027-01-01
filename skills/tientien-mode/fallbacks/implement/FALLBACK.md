---
name: implement
description: Build task by task in phase order - tests first where the spec has scenarios, done command at each checkpoint, one commit per logical step on a feature branch. Flag change (new or different behavior) or preserving (refactor, upgrade, migration).
---

# Implement (SPEC R45)

Input: the tasks (small work: the task and its acceptance), the flag:
`change` (new or different behavior) or `preserving` (same behavior:
refactor, upgrade, migration).

1. Medium or large: `## Decisions` holds the user's yes to the plan, or to a
   milestone contract that lists it (`core/autonomy.md`), or
   stop and ask for it (`fallbacks/plan/FALLBACK.md` step 7); an `(auto)`
   line is not a yes. Small work that is hard to undo, costs money, holds data that matters or is used by
   others: its yardstick of at most three points goes into the reply before the first edit, with no new gate
   (`references/yardstick.md`). Then the branch: on the default branch, create a
   feature branch first (`core/autonomy.md`, Gate 2).
2. Baseline: run the done command before the first edit and keep its
   result lines; a red baseline is reported, not fixed silently.
3. Task by task in phase order; `[P]` tasks may run in parallel only on
   separate files (`references/agents.md`). Only what the task needs: a clean-up, a new
   name, a dependency or another interface that would also be good is listed in the reply as "seen, not done".
   What the task cannot do without is a Discovery, or Gate 1 again.
   - `change`: write the failing test for a scenario first, see it fail
     for the right reason, then make it pass.
     A test earns its place when it can fail for a fault someone would notice. One that
     guards nothing any more is proposed for removal with the reason, never just removed.
   - `preserving`: the done command is green before and after each move;
     no test changes its expected behavior. Upgrade or migration (S20):
     add a compatibility check (old and new side by side, or the old
     data read by the new code) before switching.
4. A shortcut is said when it is taken, and kept for the report (`references/yardstick.md`, Shortcuts;
   its "While it is built" holds where there is a yardstick).
   Mark the task `[X]` when its check passes. Something unexpected that changes the work: a
   line in the plan's `Discoveries` before the next edit (`core/autonomy.md`).
5. Fix loop: a failing check gets at most three attempts; after two
   failed fixes that share an assumption, `fallbacks/root-cause/FALLBACK.md`.
   Still red → stop the line, PARK or HALT with the evidence.
6. Checkpoint (end of a story phase): the done command passes, the
   story's independent test passes; commit one logical step (Gate 2);
   note the hash in the plan's Progress.
7. A spec or plan that proves wrong mid-way: stop that task, PARK the
   change (the project `SPEC.md` is amended only after the user's yes).

## Done check

Every task `[X]`; the done command green at each checkpoint with its lines
shown; commits only on a feature branch after a green run; preserving
work shows the same behavior before and after.
