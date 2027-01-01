---
name: operate
description: Change a real environment safely - plan, dry run or diff, HALT for the user, the user runs or approves, then observe the real state and record the rollback. Use for deploy, rollback, secrets, monitoring, backups.
---

# Operate (W7, SPEC R47)

Every action on a real environment is HALT (P5): the agent prepares, the
user acts or approves each step.

0. A release, or "is it ready?": first one table, each line yes, no or does not apply, with its proof: tests and
   measures; known faults; data migration tried on a copy; settings; monitoring; the way back tried; documents.
   Where the work has a yardstick (`references/yardstick.md`), its points come first. Then one answer: go, or
   no-go with what is missing. The user decides.
1. Plan: the target environment, the change, the commands in order, what
   "healthy" looks like after (health check, log line, metric), and the
   rollback for each step. The points this work has to meet come from its yardstick; none yet: write it now
   (`references/yardstick.md`).
2. Dry run or diff first: the tool's own preview (a plan, a diff, a
   `--dry-run`), run only where it is read-only, or shown for the user to
   run. Secrets are never printed or read from `.env*`.
3. HALT: show the plan, the preview and the rollback; wait for the user to
   run each step, or to approve the agent running it.
4. Observe the real state after each step: the health check, logs or
   dashboard the plan named, as the user pastes it or as a read-only
   command shows it. "The command exited 0" is not the state.
5. Something off → the rollback, again through HALT.
6. Record what was done, the observed state and the rollback path in a
   runbook from `templates/runbook.md` (or the project's own).

## Done check

The observed state of the environment matches "healthy", and the rollback
path is written down; no step ran without the user's OK.
