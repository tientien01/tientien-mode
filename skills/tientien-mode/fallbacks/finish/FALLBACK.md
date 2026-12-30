---
name: finish
description: Close a task or milestone - final report with Done evidence, plan Result, then the user's call on push and PR. Use when verify and review are done.
---

# Finish

1. Plan: every task `[X]` or marked with a reason; the plan's `## Result`
   drafted (verified outcome, limits, follow-up).
2. Done evidence: the final report ends with it, one item per evidence
   the work type requires (`references/work-types.md`), each labelled `measured`,
   `inferred` or `guess`. A missing item makes the status
   `not done: <gap>`, never "done". Medium or large: name the change that is
   hardest to undo and how to undo it.
3. Large or authority-touching diff: the brief from
   `fallbacks/explain/FALLBACK.md` before asking to ship.
4. A milestone: `playbooks/milestone-ship.md`. A task inside one: report
   and stop; the branch stays for the milestone's PR.
5. Push, PR, merge and tags are HALT: say what would run and wait for the
   user's OK (`core/autonomy.md`).

## Done check

The report ends in Done evidence with every required item, or states
`not done` and the gap; nothing was pushed without the user's OK.
