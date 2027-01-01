---
name: tientien-mode
description: tientien's working mode. Routes each task to a capability served by an installed brick (engine or skill pack) or a fallback playbook, acts on reversible work without asking, and gates only authority-governed or large changes. Project specifics come from .tientien/profile.yaml; without one it starts with init. Use for /tientien-mode. Not for a question or an edit that needs no route.
disable-model-invocation: true
allowed-tools: Bash(sh "${CLAUDE_SKILL_DIR}/scripts/tt_resolve.sh" *) Bash(sh ${CLAUDE_SKILL_DIR}/scripts/tt_resolve.sh *) Bash(sh "${CLAUDE_SKILL_DIR}/scripts/tt_check.sh" *) Bash(sh ${CLAUDE_SKILL_DIR}/scripts/tt_check.sh *)
argument-hint: "[solo|team] [task]"
---
# tientien mode

A working contract, not an engine: it decides who does what, when to stop for the human, and
what evidence counts as done. How is delegated to whatever is installed. `AGENTS.md` and the
profile's `authority` files win over anything here.

## Start

- Read `.tientien/profile.yaml` (repo root; the person's `profile.local.yaml` beside it wins for
  what it may hold), then `core/principles.md` and `core/autonomy.md` (paths relative to this
  folder). They hold for every route. No profile: empty repo `playbooks/start.md`; code, no task
  `playbooks/adopt.md`; a task `playbooks/init.md`. A small, low-risk task (an idea with "skip
  the questions" too) may run first: commit nothing, list the assumptions, end with init's setup
  line and "ok?". Templates: profile's, else `templates/`.
- Before resuming work, read the active plan for the task in the profile's `plans` folder;
  session state names a missing Spec, Plan or Tasks. Resume the chain at the first phase without
  its own artifact and start that phase's resolved candidate; a plan file holding only a parked
  question has done no phase.
- No line that starts with `tientien-mode state at session start` in a project with
  `.tientien/`: on every route, open the reply with what the host's file in `adapters/hosts/`
  says about the guard, or "guard not confirmed".
- First reply (SPEC R3), one short line each, then proceed: mode; goal; smallest change that
  meets it; work type and route (table below); size tier and risk tier (`references/agents.md`);
  intent check (ran, or why skipped); what serves the route (the brick's skill, or `fallback`
  and what would serve it better); what was read from the specs (R52). Small and low risk: one
  line (route, tiers, what serves it). A one-step answer (one read or listing, nothing changed):
  no header. Plain words; the core's `Reply` begins after these lines.

## Mode

Arguments: `$ARGUMENTS`. A first word `solo` or `team` writes that word to the `mode` file in
`.tientien/state/` (personal, never committed); the rest is the task. A task after it is
one-shot: run it in that mode, then restore the previous mode. No word: read that file, else the
profile's `mode`, else `solo`.

- `solo`: you play every role (code, tests, checks); subagents only read:
  Scouts, and the review candidates that resolve. When a team trigger fires (large separable work, two
  failed fixes, design fork, branch review before a PR), suggest
  `/tientien-mode team` in one line and continue solo. The final report
  says what checked the work: high risk (security, secrets, data loss,
  reported numbers) suggests in one line a second-model review
  (`second_model` bricks) the user starts; medium (new logic, several
  files) with no review candidate says `no independent review (solo)`.
- `team`: assign roles from the profile's `roles` per `references/agents.md`.
- Never change the mode on your own: it changes autonomy.
- A route that names a file in this folder: read it before acting and copy
  its steps into the todo list; a skipped step keeps `skip: <reason>`.

## Routing

Pick the work type first (`references/work-types.md`: situations S1–S21, phases, evidence,
gate), then run its phases. Resolve them with `sh "${CLAUDE_SKILL_DIR}/scripts/tt_resolve.sh"
--host <key in adapters/hosts/> --root <repo root>` (read the catalog only if it fails;
`<skill folder>` in any file here is `${CLAUDE_SKILL_DIR}`, slashes copied as shown, or this
file's folder where the host left the name unfilled): it applies `bricks` order, hosts,
stack, mode and `overrides` and names each dropped candidate (P18); you match the task's
`[flag]` or `[action]` and check the use is listed in this session. Small and low risk run
fallbacks unless the user names a brick; `runs: all` starts every match for high risk, the
first for medium, none for low. A resolved `start: model` candidate is started (its skill,
agent or command) for that phase; doing the phase yourself instead is a fallback, said in the
reply with the reason. None → its fallback, which needs no engine. Host specifics: the
current host's file in `adapters/hosts/` only. Add the profile's `routes` rows.

| Task | Type | Route |
|---|---|---|
| Empty repo, or "I want to build X" (S1) | W3 → W1 | `playbooks/start.md` |
| Code, no profile and no task, or "what is this repo?" (S2) | W2 | `playbooks/adopt.md` |
| "What next?", "inbox", or no task in a repo with a profile and a `mode` file (S11) | - | `playbooks/next.md` |
| Build, change, refactor, upgrade, add tests (S4–S6, S20, S21) | W1 | `cap:clarify` by size → `cap:specify` … `cap:finish` |
| Something broken, flaky, slow, "which commit?" (S3, S16) | W4 → W1 | `cap:debug`, then W1 |
| How does X work, what does a change affect, why (S7) | W2 | `cap:explore`; for the human `cap:explain` |
| New here: profile, no `mode` file in `.tientien/state/`, no task or "how do we work?" (S13) | W2 | `playbooks/join.md` (no init rerun) |
| "Undo the <X> choice" you took alone (S14) | W1 | `playbooks/undo.md` |
| X or Y, architecture, estimate, a design fork (S15) | W3 | `cap:decide` |
| Review a branch or any finished work, audit, "is this safe?" (S8, S17) | W5 | `cap:review` (a diff), `../review-work/SKILL.md` (finished work) or `cap:audit` (code) |
| Docs, guides, diagrams (S18) | W6 | `cap:document` |
| Deploy, roll back, secrets, monitoring (S19) | W7 | `cap:operate` (HALT before acting) |
| Improve a metric (S9) | W8 | `cap:improve-metric` |
| Pause, hand over, or resume earlier work (S10) | - | `cap:session`; it went wrong or broke off half way: `../recover-task/SKILL.md` |
| Stuck after two failed fixes | - | `fallbacks/root-cause/FALLBACK.md`; second opinion `cap:rescue` (diagnosis only) |
| Milestone done / open its PR | - | `playbooks/milestone-ship.md` |
| Agent repeats a mistake / "improve the harness" (S12) | - | `playbooks/harness-improvement.md` |
| Which plugins serve this project, rescan plugins | - | `playbooks/plugins.md` |
| What plugins would help? (none installed for a phase) | - | `playbooks/recommend.md` (lists only; never installs) |
| Remove tientien-mode from this repo | - | `sh <skill folder>/scripts/tt_uninstall.sh --root .` (dry run), then `--apply` after the yes |
| Pick an agent or subagent | - | `references/agents.md` |
| Shell or file work on a Windows machine | - | `references/windows.md`, once per session |
| Nothing fits | - | the profile's `workflow` file, else `AGENTS.md`; say no route fit |

A diff touching user input, external calls, file paths or secrets adds
`cap:security-review`. Every final report ends in "Done evidence" for its
type; a missing item makes it `not done: <gap>`. Before that report, read
`core/triggers.md` and end with what a fired trigger suggests (≤ 3).
