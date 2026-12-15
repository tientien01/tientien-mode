---
name: tientien-mode
description: tientien's working mode. Routes each task to a capability served by an installed brick (engine or skill pack) or a fallback playbook, acts on reversible work without asking, and gates only authority-governed or large changes. Project specifics come from .tientien/profile.yaml; without one it starts with init. Use for /tientien-mode.
disable-model-invocation: true
argument-hint: "[solo|team] [task]"
---

# tientien mode

A working contract, not an engine: it decides who does what, when to stop
for the human, and what evidence counts as done. How is delegated to
whatever is installed. `AGENTS.md` and the profile's `authority` files win
over anything here.

## Start

- Read `.tientien/profile.yaml` (repo root), then `core/principles.md` and
  `core/autonomy.md` (paths relative to this folder). They hold for every
  route. No profile: an empty repo takes `playbooks/start.md`, a repo with
  code `playbooks/adopt.md`; otherwise `playbooks/init.md`, then the task.
- Templates: the profile's `templates`, else this folder's `templates/`.
- Before resuming work, read the active plan for the task in the profile's
  `plans` folder; injected session state only lists the plans.
- First reply (SPEC R3), one short line each, then proceed: mode; goal;
  smallest change that meets it; route (table below); size tier and risk
  tier (`references/agents.md`); intent check (ran, or why skipped); what
  serves the route (the brick's skill, or `fallback` and what would serve
  it better); what was read from the specs (R52).

## Mode

Arguments: `$ARGUMENTS`. A first word `solo` or `team` writes that word to
the `mode` file in `.tientien/state/` (personal, never committed); the rest
is the task. A task after it is one-shot: run it in that mode, then restore
the previous mode. No word: read that file, else the profile's `mode`,
else `solo`.

- `solo`: you play every role (code, tests, checks); read-only Scout
  subagents only. Second-model bricks (`second_model` in
  `catalog/bricks.yaml`) run only when the user starts one. When a team
  trigger fires (large
  separable work, two failed fixes, design fork, branch review before a
  PR), suggest `/tientien-mode team` in one line and continue solo.
- `team`: assign roles from the profile's `roles` per `references/agents.md`.
- Never change the mode on your own: it changes autonomy.
- A route that names a file in this folder: read it before acting and copy
  its steps into the todo list; a skipped step keeps `skip: <reason>`.

## Routing

Pick the row, then resolve its capability in `catalog/bricks.yaml` (the
rule is at its top): brick in the profile's `bricks`, current host in
`hosts`, `when` matching the profile's `stack` and the task, listed in this
session; the profile's `overrides` win. `runs: all` starts every match.
None, or no capability → the fallback, which needs no engine.
Host specifics: the current host's file in `adapters/hosts/` only. Add the profile's `routes` rows.

| Task | Capability | Fallback |
|---|---|---|
| Empty repo, or "I want to build X" (S1) | - | `playbooks/start.md` |
| Code but no profile, or "what is this repo, where do I start?" (S2) | - | `playbooks/adopt.md` |
| "What next?", or no task in a repo with a profile (S11) | - | `playbooks/next.md` |
| New capability | `cap:implement` (change) | plan, failing test, implement, done command, self-review |
| Something broken | `cap:debug`, then `cap:implement` (change) | failing regression test, fix, done command |
| Works, but should behave differently | `cap:implement` (change) | update tests to the new behavior, change, done command |
| Same behavior, better structure | `cap:implement` (preserving) | done command green before and after each move |
| Understand code / "how does X work" | `cap:explore` | read-only subagent, summary with `file:line` |
| Explain for the human / before shipping a large diff | - | `fallbacks/explain/SKILL.md` |
| Unclear requirement or acceptance criteria; medium or larger feature or behavior change | `cap:clarify` | `fallbacks/clarify/SKILL.md` |
| Improve a metric | `cap:improve-metric` | `fallbacks/measure/SKILL.md` |
| Design fork an experiment can settle | - | prototype the options, measure, then pick; don't ask the user |
| Large or multi-phase work | `cap:plan`, then save its plan as a file from the plan template in the profile's `plans` folder | one plan file from the plan template; plan only, no code |
| Pause or stop mid-task | `cap:session` (save) | update the active plan's Progress |
| Resume earlier work | `cap:session` (resume) | read the active plan |
| Review a diff | by risk tier (`references/agents.md`): self-review, independent review, Skeptic; whole branch: `cap:branch-review` | read-only reviewer subagent |
| Stuck after two failed fixes | - | `fallbacks/root-cause/SKILL.md`; its second opinion is `cap:rescue` (diagnosis only) |
| Milestone done / open its PR | - | `playbooks/milestone-ship.md` |
| Agent repeats a mistake / "improve the harness" | - | `playbooks/harness-improvement.md` |
| Pick an agent or subagent | - | `references/agents.md` |
| Shell or file work on a Windows machine | - | `references/windows.md`, once per session |
| Nothing fits | - | the profile's `workflow` file, else `AGENTS.md`; say no route fit |

Add a security review (`cap:security-review`; fallback: a read-only
reviewer subagent on input, external calls, file paths and secrets) whenever
the diff touches user input, external API calls, file paths, or secrets.
