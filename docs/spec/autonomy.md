# Autonomy, modes and roles

Part of section 6 of [`SPEC.md`](../../SPEC.md), the product authority
for this repo; requirement IDs never change and section numbers stay as
they were before the split (R51 step 4).

## 6.2 Autonomy

- R6. PROCEED / PARK / HALT and the ask gate per `core/autonomy.md`, with:
  - the ask gate's "cheap and reversible with git → take the recommended
    option" shortcut does **not** apply to user-visible behavior, scope,
    UX, data or cost (P13, P17);
  - "an experiment can settle it" applies only to forks with an objective
    measure, not to taste or product choices;
  - parked questions open every report (top, not end); when most remaining
    steps depend on a parked answer, stop and HALT instead of building on
    the guess;
  - an engine's own intent and design gates are kept; only its commit and
    plan-approval gates are replaced by this mode's (P18).
- R7. Every auto decision is logged in the active plan's `## Decisions` as
  `YYYY-MM-DD (auto): choice — reason (commits: <hash>…)`, so it can be
  undone (R39). With no plan file the decision goes in the commit message.
  The final report of medium and large work names the change that is hardest
  to undo and how to undo it.
- R8. Commits only on a feature branch, after the done command passes, one
  logical step per commit. Never on the repository's default branch, read
  from git (`origin/HEAD`, else the current branch at init), never assumed
  to be `main`. Every playbook and fallback follows this rule; none commits
  on its own terms. A project whose `done` is empty has no project check:
  run what proves the task, commit, and say `no project check` in the
  report.

## 6.6 Modes and roles

- R18. `solo` (default): one agent plays every role; read-only Scout
  subagents, and the read-only review candidates the catalog resolves
  (labelled "same model, fresh context"); second-model engines only when
  the user starts them. No catalog candidate or fallback may start a
  second model on its own in solo (a second-model candidate is `start:
  user` or `ask`).
- R19. `team`: roles from the profile's `roles`; Test-author writes tests
  without reading the implementation; Builder may not edit them
  (`tt_guard.sh`); ≤ 2 review-fix rounds, then report both sides.
  Read-only roles can run read-only commands (`git diff`); the Reviewer
  and Skeptic see the working-tree diff, including uncommitted changes.
  Merge rule, one for all files: the Lead merges a worker's worktree into
  the feature branch; merging into the default branch is always HALT.
  The Lead names on the task card the process skill that fits the role,
  phase and host, with the reason, or "none fits". The worker opens it
  before its first edit and reports the skills it used. A domain skill on
  the card is a hint. A role on a host that needs a tool to start skills is
  given it; its other permissions do not change.
  When a role's list in the profile names both vendors, the Reviewer uses
  the vendor that is not the Lead's, if consent and the wave's measurement
  allow it; otherwise it runs on the host in a fresh context, labelled "not
  cross-vendor checked". A worker started on another vendor starts no agent
  itself. Its run leaves a receipt with the model, the base commit and a
  hash of what it read; without a usable result it counts as unchecked, and
  when the change differs it no longer counts. The Lead commits a writer's
  change after the guard passes. No worker changes the plan, the profile,
  the decisions or an authority file.
  A writer on another vendor works alone, one at a time, in its own linked
  worktree, on a part with its own files, whose acceptance check exists
  before it starts. A vendor whose program cannot keep a shell inside that
  folder gets no shell there: it edits files, and the Lead runs the checks.
- R20. The agent never changes mode itself; in solo it may suggest, in
  one line, `team` when a team trigger fires, or a second-model review
  the user starts when the risk tier is high.
