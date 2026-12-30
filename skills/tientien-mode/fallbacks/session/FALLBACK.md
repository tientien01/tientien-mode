---
name: session
description: Save or resume work through the active plan file, so any agent from any vendor can continue. Use when pausing or stopping mid-task, and for "continue where we left off".
---

# Session (save and resume, P7)

State lives in the repo, never in vendor memory.

Save:

1. In the active plan (the profile's `plans` folder; none for medium or
   large work → create it from `templates/plan.md`): tick finished tasks,
   add the Progress line with its evidence, log new Decisions and open
   questions under Needs your input. A phase a candidate's `covers`
   served gets `- [x] <phase>: served by <use>`.
2. Write one "Next" line in Progress: the exact next step and the file it
   starts in.
3. Uncommitted work: commit it per Gate 2 when the done command passes;
   otherwise say in the plan what is uncommitted and why.

Resume:

1. Read the active plan for the task, `git status` and the current
   branch; an interrupted interview resumes from `.tientien/state/`
   (`fallbacks/clarify/FALLBACK.md`).
2. Say in three lines where the work stands: done, next, open questions
   (parked questions first). Done comes from Progress and ticked tasks,
   never from which headings exist: an absent section is a phase not run,
   and a section alone does not make its phase done.
3. Continue from the "Next" line; do not redo finished tasks. A plan
   without its Spec, Plan or Tasks section runs that phase first, before
   any code, whatever the "Next" line says (the session state names it),
   unless Progress has `- [x] <phase>: served by <use>`.

## Done check

Save: the plan holds the next step and every decision made; nothing is
lost if the session ends now. Resume: the next step came from the plan,
not from memory.
