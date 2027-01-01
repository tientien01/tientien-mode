---
name: finish
description: Close a task or milestone - final report with Done evidence, plan Result, then the user's call on push and PR. Use when verify and review are done.
---

# Finish

1. Plan: every task `[X]` or marked with a reason; the plan's `## Result`
   drafted (verified outcome, limits, follow-up). A Discovery that still holds after this plan: a rule for
   agents is offered as a test, else one line in `AGENTS.md`, written after the yes; anything else: offer `../capture-knowledge/SKILL.md`.
2. Done evidence: the final report ends with it, one item per evidence
   the work type requires (`references/work-types.md`), each labelled `measured`,
   `inferred` or `guess`. A missing item makes the status
   `not done: <gap>`, never "done". Medium or large: name the change that is
   hardest to undo and how to undo it. Any size: the shortcuts, or "no shortcuts". With a yardstick: the three
   answers of `references/yardstick.md`, At the end.
3. Report (SPEC R22), for code work of medium or large size, once per plan, wave or
   milestone, as soon as that piece is finished: `docs/reports/<NNN>-<name>.md` (a project that
   has only `docs/milestones/` keeps that folder), the next free number, in `language.chat`.
   Read `../work-report/SKILL.md` (from this skill's folder) and follow it. Not there (an old copy): `templates/work-report.md`, every
   fact from the plan and `git log`. Medium: every part, shorter. Large, authority-touching, or a
   milestone: every part. `scripts/tt_report.sh <report>` says `ok`; then
   commit it, and give its path in the final reply. Small work: the reply says what changed and why, no file. An older
   report is not rewritten for new work.
4. A milestone: `playbooks/milestone-ship.md`. A task inside one: report
   and stop; the branch stays for the milestone's PR.
5. Push, PR, merge and tags are HALT: say what would run and wait for the
   user's OK (`core/autonomy.md`).

## Done check

Medium or large code work has its report, committed, and `tt_report.sh` says `ok`. The final reply ends in Done evidence with every required item, or states
`not done` and the gap; nothing was pushed without the user's OK.
