---
name: session
description: Save or resume work through the active plan file, so any agent from any vendor can continue. Use when pausing, stopping mid-task or handing over, and for "continue where we left off".
---

# Session (save and resume, P7)

State lives in the repo, never in vendor memory.

A session can also end without a pause (a crash, a lost connection). What the user said
and why is in the plan before the first write (`core/autonomy.md`, Reasons first).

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
4. For whoever goes on, perhaps on another host, the plan names under "Next": the
   branch, every worktree still open and what is in it, and the last check with its
   result; and what was tried and failed, with the reason, so that nobody tries it again.
   Nothing that only this conversation knows may be needed.
5. Release the lead: `sh <skill folder>/scripts/tt_lead.sh release --session <id>`.

Resume:

1. Take the lead (`core/autonomy.md`, One session leads); when another session holds it,
   ask first. Then read the active plan for the task, `git status` and the current
   branch; an interrupted interview resumes from `.tientien/state/`
   (`fallbacks/clarify/FALLBACK.md`). Changes no step of the plan names were left by a session
   that broke off: read them against the plan before you go on from them. They and the plan do not agree, or
   what is ticked is not there: `../recover-task/SKILL.md`.
2. Say in three lines where the work stands: done, next, open questions
   (parked questions first). Done comes from Progress and ticked tasks,
   never from which headings exist: an absent section is a phase not run,
   and a section alone does not make its phase done.
3. Continue from the "Next" line; do not redo finished tasks. A plan
   without its Spec, Plan or Tasks section runs that phase first, before
   any code, whatever the "Next" line says (the session state names it),
   unless Progress has `- [x] <phase>: served by <use>`.
4. Medium or large work with finished steps but no yes of the user in `## Decisions` or
   under Needs your input: ask once whether the plan was approved, log the answer, then
   go on. Do not ask again for a yes that is logged.
5. A check or review noted by the last session counts only while the change is the same:
   run the check again, and `tt_run.sh receipt` for an outside review.

## Done check

Save: the plan holds the next step and every decision made; nothing is
lost if the session ends now; the lead is released. Resume: the next step came from the plan,
not from memory.
