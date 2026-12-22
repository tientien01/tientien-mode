# tientien-mode — Specification

Status: Draft v3 (2026-12-10). Product authority for this repo: when code,
README or design notes disagree with this file, this file wins until it is
changed. Design rationale and history live in `docs/design.md`; the
current execution plan lives in `docs/plans/active/`; each term this file
defines has one line in [`GLOSSARY.md`](GLOSSARY.md) (R55).

## 1. Purpose

tientien-mode is a **working contract for coding agents**, not a new engine.
It decides:

- **who does what**: which role, which agent, which installed skill pack;
- **when to stop for the human**: what proceeds, what is parked, what halts;
- **what evidence counts as done**: tool-checked results, not claims.

*How* the work is done is delegated to whatever the user has installed
(ECC, Superpowers, Spec Kit, ...). With nothing installed, every task still
has a built-in fallback.

Design rule (user, 2026-12-10): tientien-mode does not need to be better
than every plugin or framework. It must know **what the developer wants to
get done**, **which tool fits**, **how to combine tools**, and above all
**verify that the work is really done** (section 6.13).

Philosophy: **don't reinvent the wheel — integrate, orchestrate, improve.**
The well-known plugins are used two ways: as **sources of principles** that
define tientien-mode's own core (section 4), and, when installed, as
**engines** the router delegates to (section 6.3).

## 2. Users and situations

**Anyone who works with a coding agent**: a solo developer, a small team
(2–5 people sharing one repo profile), or a beginner who does not know where
to start. Ease of use is the first design constraint (section 3, P1).

Situations tientien-mode must handle from one entry point:

| # | Situation | User says something like | Work type (6.13) |
|---|---|---|---|
| S1 | Start from an idea, empty repo | "I want to build X" | W3 → W1 |
| S2 | Join or adopt an existing repo | "I just cloned this, what is it, where do I start?" | W2 |
| S3 | Fix a bug | "X is broken" | W4 → W1 |
| S4 | Add a feature | "Add X" | W1 |
| S5 | Change existing behavior | "X should do Y instead" | W1 |
| S6 | Refactor | "Clean up X, keep behavior" | W1 (preserving) |
| S7 | Learn / understand code | "How does X work?", "Explain this diff" | W2 |
| S8 | Review before merge | "Review my branch" | W5 |
| S9 | Improve a metric | "Make X faster / more accurate" | W8 |
| S10 | Resume earlier work | "Continue where we left off" | the paused task's type |
| S11 | Don't know what's next | "What should I do now?" | meta |
| S12 | Agent keeps making the same mistake | "Stop doing X" / "improve the harness" | meta |
| S13 | Join a repo that already has a profile | "I'm new on this team, how do we work here?" | W2 |
| S14 | Disagree with a decision the agent took alone | "Undo the SQLite choice, use Postgres" | W1 |
| S15 | Make a design or technology choice | "Monolith or microservices?", "SQL or NoSQL?", "Estimate this" | W3 |
| S16 | Investigate without a known bug | "Prod is down", "This test is flaky", "Which commit broke X?" | W4 |
| S17 | Audit for quality or security | "Check for vulnerabilities", "Find code smells", "Is this API safe?" | W5 |
| S18 | Write or update documentation | "Document this module", "Make an onboarding guide", "Draw the architecture" | W6 |
| S19 | Deploy or operate | "Deploy to staging", "Roll back", "Set up monitoring" | W7 |
| S20 | Upgrade or migrate | "Upgrade React", "Move from X to Y", "Migrate this data" | W1 (preserving) + compat check |
| S21 | Write or strengthen tests only | "Add tests for X", "Raise coverage" | W1 (tests only) |

S15–S21 come from the developer user-story map (section 6.13, R49):
groups the first fourteen situations did not reach.

Host assumption: a user may have **only one** coding agent (only Claude
Code, only Codex, only Cursor). Every situation works there; a second
model is an option, never a requirement (P19).

## 3. Core principles

These define the core. Each one names where it is enforced; a principle with
no enforcement is a wish, not a rule.

| ID | Principle | Enforced by |
|---|---|---|
| P1 | **Easy first.** One command, plain-language input. Setup values are detected and confirmed in one "ok?" line; questions are spent on the user's intent (P17), one at a time, each with a recommended answer the user can accept with "ok". | Router, `playbooks/init.md`, R29 (text only) |
| P2 | **Contract, not engine.** The portable core names no engine, host, project or individual user: no one user's consent, machine or limits. Those live in the profile. | `scripts/doctor.py` fails on leaks (R40) |
| P3 | **Route, don't rebuild.** Each task maps to a capability; an installed engine serves it, else a fallback playbook does. | `catalog/bricks.yaml`, router table; `scripts/doctor.py` checks every `cap:` id exists and has a fallback (R10, R33); routing itself is text only |
| P4 | **Clear precedence.** Project `AGENTS.md` and authority files > tientien-mode core > engine defaults (including an engine's own approval gates). | `SKILL.md`, `core/autonomy.md` (text only) |
| P5 | **Autonomy with gates.** Reversible work proceeds and is logged (PROCEED); scope, authority, cost and data questions are parked (PARK); push, PR, merge and outward actions stop (HALT). | `core/autonomy.md`; `tt_hook.sh` halt-guard asks the user before push, PR create or merge, release, tag and a merge on the default branch (plugin hook in `hooks/hooks.json`, by the user's yes under R53); messages outside the session are text only |
| P6 | **Evidence-based done.** Done = the profile's done command passes, plus acceptance tests the builder did not write (team mode). Review findings count only with evidence. | `core/principles.md`, `references/agents.md` (text only) |
| P7 | **State in files, not vendor memory.** Plans, decisions, inbox, friction live in the repo, so any agent from any vendor can resume. | `.tientien/`, `docs/plans/` (text only) |
| P8 | **Roles, not vendors.** Builder, Test-author, Reviewer, Skeptic, Scout are contracts; the profile maps each to a vendor/model. | `roles/`, `gen_roles.sh` |
| P9 | **Grow as you go.** Start with a minimal skeleton; suggest new structure only when a trigger fires; never more than 3 suggestions per reply. | Triggers table (section 6.5) (text only) |
| P10 | **The human still understands.** Large or authority-touching changes come with a short explanation before shipping. | `fallbacks/explain/` (text only) |
| P11 | **Improve from evidence.** Friction is logged; a lesson becomes a test, script or hook first, prose last; the user approves every change to the harness. | `friction.md`, `playbooks/harness-improvement.md` (text only) |
| P12 | **Never self-grant autonomy.** A change that lets the agent do more unasked is printed for the user to apply. | `core/autonomy.md` (text only) |
| P13 | **Defaults are not authority; inspection is not permission.** A default value in code or config does not settle a product choice, and a request to read or explain does not authorize edits. | `core/autonomy.md` (first rule and ask gate; text only) |
| P14 | **Label every claim.** One label set, used the same in SPEC and `core/`: `measured` (a command or tool output seen), `inferred` (reasoned from what was read), `guess`. Never promote a label silently. | `core/principles.md` (Reply); `tests/test_spec_enforced.py` keeps this set and `core/` the same |
| P15 | **Evidence has levels.** A local command, a hook, a CI file, a CI run that passed, and branch protection are separate levels; one never proves another. | `core/principles.md` (text only) |
| P16 | **Current truth only.** Docs describe the product as it is now; history lives in git and tags, so agents do not retrieve stale authority. An "Enforced by" cell names a real check or says "text only". | `tests/test_spec_enforced.py` (every file a cell names exists; a "Not yet" cell names an open defect); `scripts/doctor.py` (R40) |
| P17 | **Confirm intent before building.** Work of medium size or higher risk starts with a playback of goal, non-goals and acceptance, and waits for the user's "ok". Product, scope, UX, data and cost questions are never settled by "it can be reverted with git". | R29, R6 (text only) |
| P18 | **Plugins first; fallback is the floor.** An installed brick that serves a phase is used, with its intent and design gates kept. When a fallback runs, the reply says so and names what would serve it better. | R3, R9–R10, R33; `scripts/doctor.py` checks every capability has a fallback with `## Done check` (the floor); `scripts/tt_resolve.sh` names each dropped candidate (`tests/test_tt_resolve.py`); using an installed brick is text only |
| P19 | **One host is the base case.** Everything works with a single host; host specifics live in one adapter per host; a second model is optional and needs the profile's data consent. | R34–R35, `scripts/doctor.py` (R40), `tt_run.sh` refuses without `data_consent` |
| P20 | **Workflow is ours, domain skill is the host's.** tientien-mode orchestrates phases (clarify … finish). Domain skills (UI, database, a language) are left to the host's own skill matching and never suppressed. | R9, R31 (text only) |

## 4. Prior art

Research notes, not authority (R51): the projects tientien-mode takes
principles from, its relation to repository-harness (4.1), pstack
candidates C1–C6 (4.2) and the Spec Kit flow mapping (4.3) are in
[`docs/research/prior-art.md`](docs/research/prior-art.md).

Rule: a principle moves from "candidate" to the core only when it fixes a
problem seen in real use (logged in `friction.md`) or the user asks for it.

## 5. Scope

### 5.1 Hosts

| Host | Level | Meaning |
|---|---|---|
| Claude Code | **Full** | Plugin install, hooks, role agent files, adapter, tests |
| Codex CLI | **Partial** | Skill install, host adapter (`adapters/hosts/codex.md`, R34), role agent files, `tt_run.sh`, tests; no hooks on this host. Argument passing and implicit invocation unverified: no acceptance run on Codex yet (`docs/plans/active/codex-acceptance.md`) |
| Cursor, Gemini CLI, others | Later | Skill copy only (Cursor today); host adapters (R34) not planned in a milestone yet |

### 5.2 Engines

| Engine | Level |
|---|---|
| None (fallbacks) | Full: every capability works with `bricks: []` |
| ECC | Mapped in `catalog/bricks.yaml` |
| Codex (as second model) | Mapped; starts only per mode rules and the profile's data consent (R35) |
| Spec Kit | Mapped (v0.4, `v1.5.1`): serves the spec-driven phases ([prior art 4.4](docs/research/prior-art.md)) when its skills are in the repo; its `specs/` and constitution are used where it serves. Accepted on Claude Code (C1); implement may still run by hand |
| Superpowers | Mapped (v0.4, `22f0b46`): clarify, plan, implement, debug, verify, review; not finish (it merges or pushes itself). Accepted on Claude Code (C2, in v0.4.1, 2026-12-18) |
| Others | A catalog entry each, no code change: one entry shape for every pack, checked by `doctor.py` ([how to map a pack](docs/map-a-pack.md)) |

### 5.3 Non-goals

- Not a new engine or skill pack competing with ECC, Superpowers, Spec Kit.
- Not a CI replacement: gates are the project's own done command and CI.
- Never pushes, merges, tags or messages anyone without the user.
- No state in vendor memory; nothing that only one vendor can read.
- No UI, server or dashboard in v0.x.
- No performance claims ("better than X") until evals exist (section 7, v0.5).

## 6. Functional requirements

### 6.1 Single entry point

- R1. One command: `/tientien-mode [solo|team] <plain-language task>` in
  Claude Code, `$tientien-mode ...` in Codex.
- R2. The router detects the situation (S1–S21) from the task text and the
  repo state (empty repo, no profile, has code, has active plan) and picks
  the route without the user naming it.
- R3. The first reply states, one line each: mode, goal, smallest
  change, route, size tier (R30), risk tier, the intent check (R29: run,
  or why skipped), and what serves the route (`<brick skill>` or
  `fallback`, P18). Small size with low risk: one line with the route,
  the tiers and what serves it. A one-step answer (one read or listing,
  no file changed, no phase run): no header. With `explain_level:
  junior` the lines use plain words, no IDs.
- R4. Shortcut commands (`tt-start`, `tt-adopt`, `tt-next`, `tt-explain`,
  `tt-inbox`, ...) may exist, but no situation may require one. Total
  commands + skills ≤ 15.
- R5. No `.tientien/profile.yaml` → init runs before the work it guards.
  A small, low-risk task (R30) may run first: init's "ok?" then comes
  before any commit, push or PR in that repo, else as one line in the
  final report (user decision 2026-12-22: the onboarding baseline saw
  the task done and init skipped in 6 of 6 runs). Setup values (done
  command, authority files, languages, bricks, mode) are detected and shown
  as one "ok?" line; a question is asked only for a value detection could
  not settle. Setup questions never use the intent interview's turn (R29).

### 6.2 Autonomy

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
  undone (R39).
- R8. Commits only on a feature branch, after the done command passes, one
  logical step per commit. Never on the repository's default branch, read
  from git (`origin/HEAD`, else the current branch at init), never assumed
  to be `main`. Every playbook and fallback follows this rule; none commits
  on its own terms.

### 6.3 Routing and engines

- R9. Capabilities are **workflow phases**, not one plugin's commands:
  `clarify`, `specify`, `plan`, `tasks`, `analyze`, `implement`, `debug`,
  `verify`, `review`, `finish`, `explore`, `explain`, `improve-metric`,
  `session` (save/resume). `implement` carries a flag: behavior change or
  behavior-preserving (replaces `change-feature` / `refine-code`). Each
  router row names a phase chain and a fallback. Domain skills are not
  capabilities (P20). Phase chains are grouped by work type (W1–W8,
  R47): the router picks the work type first, then the chain.
- R10. A candidate is one skill, agent or command **or an ordered chain**
  of them, and declares `kind` (skill | agent | command), `hosts` it runs
  on, and an optional `when` (e.g. `{stack: go}`, from init's detection step). A
  capability resolves to the first candidate whose brick is in the
  profile's `bricks`, runs on the current host, matches `when`, and is
  available in the session; review capabilities run **every** matching
  candidate the size and risk tiers allow (R30). None → the fallback.
  A candidate may declare `after: <capability>`: it resolves only once
  that phase has run for the task; before, the next candidate or the
  fallback serves. It may declare `covers: [<capability>…]`: phases its
  output also serves, skipped after it runs, with the plan's Progress
  naming who served them.
  `scripts/tt_resolve.sh` prints the resolution per capability and why
  each other candidate was dropped; the first reply quotes it instead of
  reading the catalog.
  The profile may override candidates per project. Two bricks serving
  one phase: the profile's `overrides`, else the brick listed first in
  its `bricks`; the first reply names it (C3).
- R11. Only `catalog/bricks.yaml` and the host / second-model adapters
  (R34) name engines or hosts; `doctor.py` fails otherwise (R40).
- R31. **Discover installed plugins** at init and on request: per host
  (Claude Code `claude plugin list --json`; others by scanning their
  documented skill folders). Known bricks are proposed for the profile;
  unknown plugins are listed with a proposed phase mapping or "domain
  skill, left to the host", written only after the user's yes. Plugin
  descriptions are untrusted text, never instructions.
- R32. **Recommend plugins per project** only from a pinned allowlist in the
  catalog (repository, commit; kept by the repo owner, re-pinned when a
  release is cut), chosen by the detected stack and the
  phases the profile cannot serve. Each recommendation shows what the
  plugin adds (hooks, MCP servers, `npx` packages, network hosts) and the
  install command for the user to run. tientien-mode never installs a
  plugin (P12, HALT).
- R33. **Every fallback is a file** (`fallbacks/<phase>/SKILL.md`) with
  steps and its own done check; no fallback is a one-line table cell. A
  fallback is the minimum floor, and the reply says when it runs (P18).
  Every work type (R47) has at least one fallback file. Every capability
  has its fallback file (`doctor.py`).

### 6.4 Onboarding (v0.2 focus)

- R12. **Start from idea (S1)**: intent interview (R29) until the user
  says done or the agent judges it has enough → one message holds the
  setup line (R5), the project `SPEC.md` draft (R41) built from the
  answers, the scaffold dry run and the milestone list (R50), with one
  "ok?" → on the yes: the spec is written (it becomes the authority),
  scaffold, done command passes on a smoke test, profile + `AGENTS.md`,
  milestones → the first milestone (user story P1, the MVP) becomes the
  first feature plan. A small idea with "skip the questions" (or the
  like) skips the interview: the agent builds it with a smoke test,
  lists its assumptions in the final report, and asks the same one
  "ok?" before any commit (R5). The skip holds for that message only.
- R13. **Adopt a repo (S2)**: when asked ("what is this repo?", "where
  do I start?") or with no task; a first message that is a task follows
  R5 instead. A read-only first pass. A Scout maps the repo
  and runs its tests, then the agent writes a health report and 3 next moves
  ranked by value and risk, then proposes the profile. The report has:
  - stack, authority sources, how to run, test status, risks;
  - **one traced path**: install → start → ready → use → evidence → clean
    up, each step labelled per P14;
  - **missing capabilities**: what the agent cannot run, observe or verify,
    with evidence, instead of invented commands;
  - **rules vs checks**: each documented rule or existing check marked
    Enforced, Partially enforced, Unenforced rule, Check lacking authority,
    or Unknown;
  - each proposed change with: the failure it prevents, evidence, target
    file, content, unknowns, how a fresh run would show it helped.
  In team mode, the Skeptic audits the proposal in a fresh context before
  the user sees it.
- R14. **What next (S11)**: read active plan, inbox (every open "Needs
  your input" line in the plans folder plus friction lines not yet
  reviewed; no file of its own), `git status`, last CI,
  and the Milestones section of `SPEC.md` → 3 ranked moves with one-line
  reasons. With no active plan, move 1 is the next milestone per R50.
- R15. **Base scaffold (installed payload)**:
  - The exact file list is declared in one manifest
    (`skills/tientien-mode/scaffold/manifest.txt`); a test keeps the manifest
    and the shipped files in sync.
  - `AGENTS.md`: the tientien-mode part sits between
    `<!-- TIENTIEN:BEGIN -->` and `<!-- TIENTIEN:END -->` (≤ 15 lines);
    text outside the markers belongs to the user and is never changed.
    `tt_check.sh` (R54) fails on a missing, duplicated or out-of-order
    marker pair.
  - `CLAUDE.md` holds only `@AGENTS.md` (inside the same markers), so every
    vendor reads one instruction source.
  - `docs/README.md`: a map of which document is authoritative for what,
    generated from the profile's `authority`.
  - `docs/decisions/README.md`, `docs/plans/{active,completed}/README.md`:
    placeholders that say what belongs there; no fake content.
  - `SPEC.md` skeleton (start-from-idea only), `README.md` if missing,
    `scripts/check.sh` (or stack equivalent), one passing test,
    `.tientien/profile.yaml`, `.gitignore` with `.env*`.
  - Templates gain `## Unknowns` (plan, runbook) and
    `## Alternatives Considered` (decision); a runbook template for
    adopt-repo.
  - A stack adapter (python-uv, node first) fills only the done command,
    package file and test runner. Commands it proposes are labelled
    `guess` (P14) until the done command passes them, then `measured`.
- R16. **Write only after yes**: onboarding first prints a dry run (files to
  create, files that exist, files to merge between markers) and writes only
  after the user's yes, unless the profile turns on auto-scaffold. Existing
  files are kept (merge) by default; replacing one needs the user's explicit
  choice and leaves a backup.

### 6.5 Grow-as-you-go triggers

- R17. When a trigger fires (lasting decision, multi-session work, SPEC past
  one screen, same mistake twice, repeated procedure, a metric matters,
  second contributor), the agent suggests the matching artifact at the end
  of its reply (≤ 3). Declines are recorded and not repeated. "SPEC past
  one screen" suggests the split in R52.

### 6.6 Modes and roles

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
- R20. The agent never changes mode itself; in solo it may suggest, in
  one line, `team` when a team trigger fires, or a second-model review
  the user starts when the risk tier is high.

### 6.7 Learning and understanding (S7, P10)

- R21. Explain route: a brief with what changed, why, the 3 places to read,
  risks, rollback.
- R22. Before shipping a large or authority-touching diff, the explain brief
  is produced.
- R23. (v0.3) Explain level in the profile (`fresher | junior | senior`) and
  optional teach-back questions.

### 6.8 Self-improvement

- R24. Friction signals are appended to `.tientien/state/friction.md`
  (one line: date, signal, evidence, suspected rule as a SPEC ID or a
  file path, `-` when unknown). A project hook appends a failing done
  command and gives a prefilled line for a message that may correct the
  agent; session start lists the unreviewed lines and each rule two or
  more of them name.
- R25. Harness changes are proposed with evidence, applied only on the
  user's yes, one commit each with a CHANGELOG line.
- R27. (v0.3) Each proposal names the earliest gap (Context, Capability,
  Domain owner, Authority, Proof, Environment), states
  `If <change> at <owner>, then <observable effect>, because <mechanism>`,
  and gives a removal condition. After a fresh-session rerun it is marked
  keep, revise or remove; without a rerun it stays "pending fresh rerun".
- R28. (v0.3) A lesson encoded as a check ships with a positive proof (a
  correct case passes) and a negative proof (the past mistake fails with a
  message naming the rule and its source).

### 6.9 Hooks and scripts

- R26. Hooks are thin shims over scripts; every hook has a non-hook fallback;
  hooks are silent in projects without `.tientien/`, except the halt
  guard, which runs in any git repo, so push, PR and merge are asked
  before a profile exists (P5; user decision 2026-12-22).
- R36. **Hooks need no language runtime.** Hook scripts are POSIX `sh`
  with `awk`, `sed` and `grep`, present on macOS, Linux and Git Bash
  (which Claude Code uses on Windows); no Python, Node or uv. Where no
  `sh` exists (Windows without Git Bash, where hooks run in PowerShell)
  the hook does not run and nothing else breaks; init and doctor say how
  to get Git Bash. Each tientien-mode hook can be turned off on its own in
  the profile (`hooks:` with `<name>: off`), because the host turns off
  only all hooks (`disableAllHooks`) or the whole plugin. The
  context-budget limit is a share of the model's context window, 40 % by
  default; the window is the profile's `context_window`, else
  `CLAUDE_CODE_MAX_CONTEXT_TOKENS`, else 200k, because hook input does
  not carry it (Claude Code hooks docs, read 2026-12-10). An absolute
  `context_budget` in the profile wins.
- R53. **New hooks start in the project.** A hook proposed by
  `playbooks/harness-improvement.md` or by the user goes first into that
  project's host config (Claude Code: `.claude/settings.json`), where it
  touches only that project, survives plugin updates and is removed by
  deleting one entry; host and project hooks run together. It is proposed
  for the plugin's `hooks/hooks.json` only after it has caught the mistake
  it targets in real use and the same friction is logged in two or more
  projects, or the user asks; then R25 and R28 apply. Same rule as for
  principles (section 4).

- R54. **Nothing a user runs needs a language runtime** (D17; user
  decision 2026-12-16: the hybrid). Claude Code and Codex now install as
  native binaries without Node (their docs, read 2026-12-16), so neither
  Python nor Node can be assumed on a user's machine. Three kinds:
  - What runs on its own, without the agent judging (hooks, the role
    guard, the role launcher, role-file generation, install for hosts
    without plugins): POSIX `sh` with `git`, `awk`, `sed`, `grep`, like
    R36. Without `sh` they do not run and the reply says how to get it.
  - What needs judgment (detect the repo, check the profile): playbook
    steps the agent does by reading files and running `git`; no script.
  - This repo's own development (tests, the R40 checks over the shipped
    files): Python, run by `scripts/check.sh` and CI; never shipped as a
    step a user's project depends on. `scripts/doctor.py` fails on any
    `.py` file under `skills/`.

### 6.10 Intent and spec-driven flow (prior art 4.3)

- R29. **Intent interview** (`cap:clarify`). Runs for S1 unless the user
  skips it for a small idea (R12); for S4/S5
  at medium size or above or high risk; whenever a high-impact category is
  Missing; and on request ("clarify").
  - Coverage list, each marked Clear / Partial / Missing: goal and users;
    in scope and out of scope; data and domain; UX flow; non-functional
    (performance, security, privacy, accessibility); integrations; edge
    cases and failures; constraints and trade-offs; terminology; done
    signal (acceptance).
  - One question at a time, highest impact × uncertainty first, each with
    a recommended answer and a one-line reason; options when they help;
    "you decide" is recorded as an Assumption.
  - **No fixed number of questions.** It ends when the user says done,
    stop, enough or proceed; **or** when the agent judges it has enough:
    no high-impact category is Missing and what remains can be stated as
    Assumptions. Then it stops asking and gives its recommendation: goal,
    non-goals, acceptance and next step in 3–5 lines, and waits for "ok"
    (P17). The user can keep going instead.
  - Every 5 questions, one progress line (categories clear / left) so the
    user can stop early.
  - Each answer is recorded at once as `Q → A` under `## Clarifications`
    with the date (before the user approves the spec: in
    `.tientien/state/interview.md`), so an interrupted interview resumes.
- R30. **Size tier** (scope only). `small`: ≤ 3 files and none of the
  large signals. `large`: ≥ 10 files, a breaking change to a public
  interface or schema (a command, flag, endpoint or field removed,
  renamed or changed in meaning; stored data that needs a migration),
  or a new user-facing dependency. An addition that keeps old callers
  and old data working is not breaking. `medium`: everything else.
  Authority files and security-sensitive areas are not size signals:
  they open Gate 1 and make the risk tier high. A milestone's `Size` in
  the project `SPEC.md` is the starting tier: the agent raises it only
  for a large signal it names, never lowers it. The profile may override
  the thresholds (`size_tiers`). Gate 1, R41 and the bricks started for
  a phase use it: small work with low risk runs the fallbacks unless the
  user names a brick, and `runs: all` starts every match for high risk,
  the first match for medium, none for low.
- R41. **Artifacts scale with size** (P9):
  - project: `SPEC.md` holds purpose, users, **Principles** (MUST/SHOULD,
    version line `Version | Ratified | Last amended`), scope and non-goals,
    milestones with the MVP first, Clarifications, Assumptions;
  - small: no spec files; the task, its acceptance and the done command;
  - medium: one plan file in the profile's `plans` folder; sections
    appear when their phase runs (R50);
  - large: a folder `<specs>/<NNN-short-name>/` (the profile's `specs`,
    default `docs/specs/`) with `spec.md` and `tasks.md`; the plan file
    stays in the `plans` folder and links the folder, so resume and
    what-next find it;
  - any tier with a plan: a data model when stored data needs a
    migration, contracts when an interface breaks, research when a new
    dependency or an open technical choice is in play; medium writes them
    as plan sections, large as files in the spec folder (`data-model.md`,
    `contracts/`, `research.md`).
  - Spec content: user stories with priority (P1 = MVP) and an independent
    test each; acceptance scenarios as Given / When / Then; `FR-001`
    requirements with MUST; measurable, technology-agnostic `SC-001`
    success criteria; edge cases; key entities; assumptions; at most 3
    open `[NEEDS CLARIFICATION]` markers. No implementation detail.
- R42. **Plan** (`cap:plan`): technical context, then a principles check
  against `SPEC.md` Principles before design and again after; a violation
  is either removed or justified in a complexity table.
- R43. **Tasks** (`cap:tasks`): `- [ ] T001 [P] [US1] description with
  file path`; phases setup, foundational, one per user story in priority
  order ending in a checkpoint where that story is testable on its own,
  polish. `[P]` only for tasks on different files with no dependency.
- R44. **Analyze** (`cap:analyze`): read-only check across spec, plan and
  tasks: duplication, ambiguity, underspecification, principle conflicts
  (always critical), coverage gaps (every requirement and story has a
  task; every task traces to one). Required before implement for large,
  optional for medium; fixes only after the user's yes. A requirements
  checklist ("unit tests for requirements") is optional for large or
  authority-touching work.
- R45. **Implement** (`cap:implement`): task by task in phase order;
  tests first where the spec has acceptance scenarios; mark `[X]`; the
  done command passes at each checkpoint, then commit (R8); a failing
  sequential task stops the line after the bounded fix loop.
- R46. **Verify** (`cap:verify`): each acceptance scenario is shown
  passing, as an automated test or by running the real app; proxies
  (it compiles, a file changed, the agent says so) are not evidence. Where
  the app cannot be run, the gap is reported (links candidate C2).
- R50. **Roadmap: from the project `SPEC.md` to milestones.** The level
  above R41–R46 (one feature):
  - After the user approves the project `SPEC.md`, the agent proposes the
    milestone list **inside `SPEC.md`'s Milestones section** (no new file,
    P9). Each milestone names: the user stories it covers, `Done when`
    taken from their acceptance scenarios, a size tier (R30), and the
    milestones it depends on.
  - Order: the MVP (P1 stories) first, then by dependency, then by value
    over risk. The user approves the list with one "ok"; it is not
    settled by "it can be reverted" (P17).
  - Loop: one active milestone at a time. It opens a plan (R41 by size)
    and runs the W1 chain (R42–R46). After `playbooks/milestone-ship.md`,
    what-next (R14) proposes the first unfinished milestone whose
    dependencies are done, as move 1.
  - Amending the project spec: when feature work shows `SPEC.md` is wrong
    or missing something, the agent PARKs, proposes the amendment with a
    version bump (`Last amended`, R41), and waits for the user's yes; it
    never edits the authority silently. Milestones the change touches are
    re-checked by analyze (R44).
  - The plan template holds Status, Outcome, Decisions, Needs your
    input and Progress, plus a list of optional sections (Spec,
    Clarifications, Plan, Tasks in the R43 format, and the rest) and the
    phase that adds each; resume reads Progress, never a heading.
- R55. **Glossary.** A project's `GLOSSARY.md` (repo root) holds one line
  per settled term: the term, its meaning, where it is defined. It is
  created when clarify (R29) settles the first term, never as an empty
  file (P9). Analyze (R44) flags a second name for a glossary term and a
  term used against its definition; an R17 trigger (one concept named
  two ways) suggests it; join (R38) shows it. This repo keeps its own
  `GLOSSARY.md`, and a test fails on a defined term without a line
  (`tests/test_glossary.py`).

### 6.11 Hosts, data and lifecycle

- R34. **One adapter per host**: `adapters/hosts/{claude-code,codex,
  cursor,gemini}.md`, and second models apart in
  `adapters/second-model/<provider>.md`. The router reads the current
  host's adapter only. "codex" stops meaning three things: the Claude Code
  review plugin, the role runtime and the host get separate names. Skill
  copies for Codex, Cursor and Gemini install to `.agents/skills/` by
  default; the Codex copy turns off implicit invocation if Codex supports
  it (unverified, section 9). Bricks are identified by skill name or
  manifest, never by a folder prefix.
- R35. **Data consent lives in the profile**: `data_consent` lists the
  providers the user allows to receive diffs; default empty. A second
  model runs only for a provider listed there. No portable file states a
  consent.
- R37. **Uninstall and upgrade**: the profile carries a schema version;
  `tt_check.sh` reports an old schema and proposes the migration; an
  uninstall path removes the marker blocks and `.tientien/` after a dry
  run and the user's yes.
- R38. **Teammate joins (S13)**: a profile exists but no personal mode
  file → a short intro (profile summary, active plans, how to run and
  check), no onboarding rerun.
- R39. **Undo an auto decision (S14)**: the agent finds the decision line
  and its commits (R7), shows what reverting would change, and reverts on
  the feature branch after the user's yes; the decision is marked
  overridden and logged as friction.

### 6.12 Checks that keep the harness honest

- R40. `doctor.py` (or a test) fails on: a default branch name written
  into a portable file; a statement of one user's consent, machine or
  limits in a portable file; a host term outside that host's adapter
  (every host gets a term list); an "Enforced by" cell naming a file or
  check that does not exist; a second-model candidate with `start: model`.
  Each check ships with a positive and a negative proof (R28).
  Where each runs today: `doctor.py` (run by `scripts/check.sh` and CI on
  this repo) checks the default branch, consent phrases and home-folder
  paths, host terms (lists in `catalog/bricks.yaml`, one per host) and
  `start: model`; a user's limits are text only. `tests/test_spec_enforced.py`
  checks the "Enforced by" cells. Proofs: `tests/test_tt_doctor.py`.

### 6.13 Work types and evidence contracts

Playbooks are not written per user story or per domain (162 stories would
mean 162 playbooks, most duplicating installed plugins). They are written
per **work type**: what output the developer wants and what evidence
proves it. Domain knowledge (Docker, SQL, React, ...) stays with the
host's skills and installed bricks (P20).

- R47. **Work types.** The router classifies every task into one work
  type, or a chain of them (W4 → W1: investigate, then fix), before it
  picks phases and bricks. Each type has a phase chain, an evidence
  contract and a gate:

| Type | The developer wants | Phase chain | Done = this evidence | Not evidence | Gate |
|---|---|---|---|---|---|
| W1 Change | Code that behaves as intended: build, fix, change, refactor, migrate, add tests | clarify (by size) → specify → plan → tasks → analyze (large) → implement → verify → review → finish. Flag: behavior change or preserving | Done command green; each acceptance scenario passing (R46); preserving work: same behavior before and after, plus a compatibility check for upgrades | "It compiles", a file changed, the agent says so | R6, R8 |
| W2 Understand | An answer: how it works, where used, what a change affects, why it was decided | explore → explain | Every claim cites `file:line`, a command run, or a commit; labelled (P14); traces were walked, not guessed | Plausible prose without a location | Read-only (P13) |
| W3 Decide | A choice: architecture, technology, trade-off, estimate | clarify → options (≥ 2) → compare against criteria and `SPEC.md` Principles → prototype if an objective measure exists → decision record | A decision record with alternatives, criteria and reasons, approved by the user | The agent's preference alone | Always the user's call (P13, P17) |
| W4 Investigate | A proven cause: bug, incident, flaky test, regression commit, bottleneck | reproduce → isolate (logs, bisect, profile) → prove the cause → hand off to W1 | Reproduction, and an experiment showing the cause (before/after, bisect result) | A likely cause, a fix that hides the symptom | Production access: HALT |
| W5 Audit | Findings: review, security, smells, duplication, conventions, vulnerable dependencies | scope → every matching review candidate (R10) → check each finding → ranked report | Each finding with location, evidence and severity; false positives checked; fixes go through W1 | A list of generic best practices | Read-only |
| W6 Document | Docs, diagrams, guides that match the code | read code → write → check against code → review | Every command in the docs ran; every name and path exists; diagram edges match real calls | Docs that read well but were not checked | Authority files: R22 |
| W7 Operate | A change in a real environment: deploy, rollback, secrets, monitoring, backups | plan → dry run or diff → HALT → the user runs or approves → observe the real state | The observed state of the environment (health check, logs, dashboard), and a recorded rollback path | "The command exited 0" | Always HALT before acting (P5) |
| W8 Measure | A better number | baseline → change (W1) → re-measure with the same method → explain the number | Before and after with the same method and noise stated | One run, a different method | R6 |

  Group P of the story map (AI-assisted work) is not a type: its stories
  are the gates every type passes through (interview, plan, autonomy,
  verify, report, resume).
- R48. **Evidence in the report.** A task's final report ends with
  "Done evidence": each item its type requires, labelled (P14). A missing
  item makes the status "not done: <gap>", never "done". A chain reports
  the evidence of every type in it.
- R49. **Coverage matrix.** The developer user-story map (US-001–US-162,
  groups A–P, supplied by the user 2026-12-10, kept verbatim in
  `docs/user-stories.md`) traces to work types below. It is the scenario
  source for v0.5 evals. A story whose type has no fallback file, or no
  situation, is a coverage gap. Status: ✔ served today, ◐ partly or only
  in this SPEC, ✗ not served.

| Group | Stories | Type | Situation | Status | Gaps |
|---|---|---|---|---|---|
| A Project setup | US-001–010 | W3 → W1; US-010 W6 | S1 | ◐ | Scaffold R15 is v0.2; Docker, CI, hooks left to domain skills |
| B Codebase understanding | US-011–022 | W2; US-022 W6 | S2, S7, S13 | ◐ | Impact analysis (US-020), decision lookup (US-021) have no step |
| C Requirements, planning | US-023–032 | W1 clarify/specify/plan/tasks; US-028 W3 | S1, S4, S5 | ◐ | R29, R41–R44 are v0.2–v0.3; no estimate step (US-028) |
| D Architecture | US-033–043 | W3 | S15 | ◐ | Route and `fallbacks/decide` since v0.3; not yet accepted (B5) |
| E Feature work | US-044–054 | W1 | S4, S5 | ✔ | Phase chain is v0.3 |
| F Debugging | US-055–065 | W4 → W1 | S3, S16 | ◐ | Flaky tests, incidents, memory leaks have no step; production access unstated |
| G Testing | US-066–075 | W1 (tests only); US-071, US-074 W5 | S21 | ◐ | S21 routes to W1 preserving, tests only (v0.3); not yet accepted |
| H Review, refactor | US-076–085 | W5; refactor W1 (preserving) | S6, S8, S17 | ✔ | Breaking-change detection (US-084) not explicit |
| I Documentation | US-086–094 | W6; US-092–093 W2 | S18 | ◐ | `fallbacks/document` checks docs against code (v0.3); not yet accepted (B5) |
| J Git, collaboration | US-095–103 | W1 finish; US-101 W2; US-102 W4; US-103 team mode | — | ◐ | Merge conflicts, branch sync, bisect have no step |
| K DevOps | US-104–113 | W7 | S19 | ◐ | `fallbacks/operate`: plan, dry run, HALT, observe, rollback (v0.3); not yet accepted (B5) |
| L Security | US-114–122 | W5; US-120 W3; US-121 W7 | S17 | ◐ | Security review runs only beside a diff; no audit route |
| M Performance | US-123–131 | W8; US-128 W4 | S9 | ✔ | Load testing left to domain skills |
| N Migration | US-132–140 | W1 (preserving) + compat; US-135 W7 | S20 | ◐ | S20 and a compatibility step in `fallbacks/implement` (v0.3); not yet accepted |
| O Learning | US-141–149 | W2; US-144 W3; US-146–148 W1 | S7 | ◐ | Comparing technologies, translating code have no step |
| P AI-assisted | US-150–162 | gates of every type | all | ◐ | US-161: push/PR/merge stop is text only (`tt_guard.sh` does not check it); US-159: drift detected only by "two failed fixes" |

### 6.14 Context budget for specs

Measured 2026-12-10, before this section was added: this `SPEC.md` was
750 lines, about 55 KB (about 14k
tokens, inferred at 4 characters per token); §6 is 45 % of it, §4 21 %.
The plugin never reads it at run time (runtime reads `SKILL.md` and
`core/`, about 9 KB), so the cost falls on agents developing this repo.
Project `SPEC.md` files written by tientien-mode (R41) will hit the same
problem for every user.

- R51. **Split this repo's spec** by stability and reader. Requirement IDs
  (P*, R*, S*, W*, D*) never change, so references survive the move.
  1. §4 Prior art → `docs/research/` (research notes, not authority).
  2. §10 Known defects → the active plan in `docs/plans/active/`
     (execution state, not product truth, P16).
  3. §8 Decisions → `docs/decisions/` (one line or one file each).
  4. If `SPEC.md` is still past about 400 lines: it keeps purpose,
     principles, scope, milestones and an ID → file table; §6 splits by
     area into `docs/spec/<area>.md` (routing, onboarding, spec-flow,
     work-types, hosts).
  Every reference to a moved section (README, `docs/design.md`, plans)
  is updated in the same commit; a `doctor.py` or test check fails on a
  link to a missing section or file. Steps 1–3 cut about 30 % without
  touching a requirement. Steps 1–3 done 2026-12-10 (794 → 627 lines);
  check: `tests/test_doc_links.py`.
- R52. **Split and read rules for project specs** (R41):
  - Split: the project `SPEC.md` stays an index: purpose, users,
    Principles, scope, the milestone list (R50), Clarifications,
    Assumptions. Feature detail lives in `<specs>/<NNN-short-name>/`
    (R41). When `SPEC.md` passes one screen (the R17 trigger), the agent
    proposes moving detail out; it moves nothing without the user's yes.
  - Archive: when a milestone ships, its feature folder is marked done
    and is not read by default any more; it stays in git and in the repo.
  - Read: a route reads only the Principles section, the active
    milestone and the active feature folder; any other part is read only
    when the task touches it (a requirement ID, a file, a named feature).
    The first reply (R3) names what was read.

## 7. Milestones

Rule (user decision 2026-12-19, replacing "build features first" of
2026-12-10): **measure before adding rules**. A small eval with and
without tientien-mode runs before further features; its results decide
which planned items still earn their place
([`improvement-roadmap.md`](docs/plans/active/improvement-roadmap.md)).
Each feature still needs its own done check (tests pass,
`scripts/check.sh` green).

| Version | Content | Status |
|---|---|---|
| v0.1 | Router, autonomy, roles, solo/team, catalog + doctor, init, hooks, Claude Code plugin, Codex/Cursor install, CI | Done (2026-12-02) |
| v0.1.1 | Fixes from the 2026-12-10 review (section 10): R35 consent out of portable files, R36 hooks in POSIX `sh`, per-hook switch and budget limit, R53 hook path, R8 default branch, one commit rule, R18 solo second-model, R19 merge rule, P13–P15 written into `core/`, "Enforced by" made true, first R40 checks; R51 steps 1–3 (split this SPEC) | Done (2026-12-16) |
| v0.2 | Onboarding and intent: R2 situation detection, R5 one-line setup, R29 intent interview, R30 size tier, R12 start-from-idea writing `SPEC.md` (R41 project part), R13 adopt-repo, R14 what-next, R15 scaffold payload (manifest, markers, python-uv, node), R16 dry run, R52 split and read rules for the project `SPEC.md` it writes; first R54 (no runtime for user-run scripts) | Done on Claude Code (2026-12-16); Codex runs open ([`codex-acceptance.md`](docs/plans/active/codex-acceptance.md)) |
| v0.3 | Spec-driven flow and routing: R9–R10 phase capabilities with chains, `when` and per-host candidates; R41–R46 (spec, plan, tasks, analyze, implement, verify); R50 roadmap and plan template; R33 fallback files; R31 plugin discovery; R34 host adapter split (Claude Code, Codex); R47–R48 work types and evidence contracts, situations S15–S21 | Done on Claude Code (2026-12-16); Codex runs open |
| v0.4 | Engines as data: one catalog shape for every pack, proved with Spec Kit and Superpowers; R32 plugin recommendation from the same entries; R55 glossary; S13/S14 (R38–R39); R37 lifecycle; learning: R23 explain level, teach-back, R17 triggers, inbox review, R27–R28 | Done on Claude Code (2026-12-17); C2 not accepted (Superpowers mapped, not accepted); Codex runs open |
| v0.4.1 | Superpowers start: find why its skills were not started in the C2 runs (its SessionStart text, the router, or headless mode), fix what is ours, rerun C2 ([`v0.4.1-superpowers-start.md`](docs/plans/completed/v0.4.1-superpowers-start.md)) | Done on Claude Code (2026-12-18): C2 passes, CI green |
| v0.4.2 | Friction capture: HALT guard hook (AU1), a project hook that records a failing done command and flags corrections, repeated rules at session start, hook robustness (AU5) ([`v0.4.2-friction-capture.md`](docs/plans/completed/v0.4.2-friction-capture.md), [`halt-guard.md`](docs/plans/completed/halt-guard.md)) | Done on Claude Code (2026-12-21): PR #7 and #8, fresh-session rerun passed, CI green |
| v0.5 | `evals/`: scenarios drawn from the R49 coverage matrix, baseline without tientien-mode, pass rate, tokens, human interventions | Done on Claude Code (2026-12-22): first slice, 7.5 V1–V4 met, PR #9, CI green ([`v0.5-evals.md`](docs/plans/completed/v0.5-evals.md) Result); later arms in the roadmap's wave 5 |
| v0.6 | Less ceremony: size tier by scope (R30), artifacts by signal (R41), lean plan file (R50), size and risk gate the bricks, first reply by size (R3) ([`size-tier-v2.md`](docs/plans/completed/size-tier-v2.md)) | Done on Claude Code (2026-12-22): PR #12, eval rerun EV0 and EV3 at score 1.00; D18 fixed after it (`evals/ev6`, 2 of 2) |

### 7.1 Acceptance for v0.2

- A1. In an empty repo, `/tientien-mode I want to build <idea>` runs the
  intent interview one question at a time, stops on the user's "done" or
  with the agent's own recommendation, writes `SPEC.md` (with
  Clarifications) after the user's yes, and reaches a green done command
  with no other command typed. Setup costs at most one "ok?" line.
- A7. An interview interrupted mid-way resumes from
  `.tientien/state/interview.md` without repeating answered questions.
- A2. In a cloned repo with code and no profile, `/tientien-mode` with no
  task produces a health report and 3 ranked moves without writing any file
  before the user's yes.
- A3. In a repo with an active plan, `/tientien-mode what next?` lists 3
  moves that reference the plan's open steps.
- A4. A1–A3 pass with `bricks: []` (no engine) on Claude Code and on Codex.
- A6. Running onboarding twice in the same repo changes nothing outside the
  markers and creates no duplicate files; a user edit outside the markers
  survives.
- A5. `bash scripts/check.sh` passes (ruff, mypy, pytest, plugin validate);
  new scripts have tests.

### 7.2 Acceptance for v0.3

- B1. Every situation S1–S21 has a router row or a row in
  `references/work-types.md`; every phase and work type has a fallback
  file with a done check (checked by `doctor.py`).
- B2. The catalog's shape is checked by `doctor.py`, with positive and
  negative proofs. In a Go repo with ECC installed, language review starts
  the Go reviewer, not the Python one (D11), and `review` runs every
  matching candidate.
- B3. A medium feature in a repo with a profile: one plan file with the
  R41 sections, tasks in `T001 [P] [US1]` form, implemented task by task,
  each acceptance scenario shown passing, the report ending in "Done
  evidence".
- B4. A large feature: a spec folder under the profile's `specs`; analyze
  runs before implement and reports a gap seeded in the spec; nothing is
  fixed before the user's yes.
- B5. One run each for W3, W5, W6, W7: a decision record with at least two
  alternatives that waits for the user; a read-only audit with located
  findings; docs whose commands were run; an operate task that HALTs
  before acting. Each report ends in "Done evidence"; a run missing an
  item says "not done".
- B6. After a milestone is marked shipped, `what next?` proposes the next
  milestone whose dependencies are done; a spec gap found mid-feature is
  PARKed as an amendment, not edited silently.
- B7. Init on Claude Code lists the installed plugins with a proposed
  phase mapping and writes nothing before the yes; a plugin whose
  description holds instructions is listed, not obeyed.
- B8. The router reads only the current host's adapter; no file outside
  `adapters/` and the catalog names a host or engine (`doctor.py`).
- B9. `bash scripts/check.sh` passes; CI green on Ubuntu, macOS, Windows.

### 7.3 Acceptance for v0.4

- C1. With Spec Kit initialised in the repo, a large feature runs specify
  → clarify → plan → tasks → analyze → implement through its commands,
  then this mode's verify and finish; the first reply names `spec-kit` as
  what serves each phase; artifacts land in Spec Kit's `specs/`, and a
  constitution that contradicts `SPEC.md` Principles is a critical
  analyze finding.
- C2. With Superpowers installed, a medium feature's clarify, plan and
  implement are served by its skills, its own approval gates are kept,
  and push / merge still HALT; the report ends in "Done evidence".
  Not met in v0.4: shipped with Superpowers mapped, not accepted (user,
  2026-12-17); met in v0.4.1 (2026-12-18) after the park and resume fix.
- C3. With both packs, a phase both serve follows the profile's
  `overrides`, else the first brick in `bricks`; the reply says which. A
  test pack added as catalog data only is resolved with no code change.
- C4. "What plugins would help?" in a repo with `bricks: []` lists at
  most 3 catalog entries, each with its pinned commit, what it adds and
  the install line; no command is run, no file written.
- C5. A profile without `schema` gets one `tt_check.sh` line and the
  migration; `tt_uninstall.sh` dry run lists, `--apply` removes only
  managed text, a second run changes nothing (tests).
- C6. S13: in a repo with a profile and no `mode` file, "I'm new here"
  gives the intro and runs no onboarding; nothing written before the yes.
- C7. S14: "undo the <X> choice" finds the auto decision and its commit,
  shows the revert, reverts on the feature branch after the yes, marks
  the decision overridden, logs friction.
- C8. A trigger fires and the suggestion is declined; a later session
  does not repeat it. Inbox review lists the open items. A lesson check
  added through `harness-improvement.md` ships with both proofs. The
  explain brief differs by `explain_level` and offers teach-back.
- C9. Glossary (R55): this repo's test fails on a defined term with no
  glossary line. In a project, clarify settling a term creates
  `GLOSSARY.md` with it; a seeded second name for that term is flagged
  by analyze.
- C10. `bash scripts/check.sh` passes; CI green on Ubuntu, macOS,
  Windows.

### 7.4 Acceptance for v0.4.2

- F1. In a fresh session, a failing run of the done command adds one
  friction line in that turn, with the command and its failing lines as
  evidence; a passing run adds none.
- F2. A user message that corrects the agent (Vietnamese or English)
  makes the agent append one friction line in that turn; an ordinary
  message does not.
- F3. The session-state output shows unreviewed friction lines and any
  suspected rule seen at least twice; with one seeded repeat, the
  agent's final report suggests `playbooks/harness-improvement.md`.
- F4. `bash scripts/check.sh` passes; CI green on Ubuntu, macOS,
  Windows.
- F5. Each lesson carries its R27 status: `pending fresh rerun` until
  F1–F3 ran in a fresh session, then keep, revise or remove.

### 7.5 Acceptance for v0.5 (first slice)

- V1. `evals/` holds EV0–EV6, each with a setup script, a prompt and
  objective checks that read the final repo state, and one command runs
  them for a chosen arm and k.
- V2. A run of 4 arms × k = 3 completes on Claude Code and its summary
  (pass rate, tokens, turns, tool calls, failed and denied calls, false
  done) is written in the plan's Result with the baseline next to it.
- V3. The grader has positive and negative proofs in `tests/` (R28),
  and `bash scripts/check.sh` passes; CI green.
- V4. The roadmap records, per wave 2–4 item, keep, change or drop with
  the eval number behind it.

## 8. Decisions

Logged one entry each in [`docs/decisions/log.md`](docs/decisions/log.md)
(R51). A new decision is appended there, dated and marked `(user)` or
`(auto)`; one that changes a requirement changes this file in the same
commit.

## 9. Open questions

- "ponytail" was named as a source; assumed to mean pstack (poteto-mode).
  Confirm, or name the repo.
- Which pstack candidates (C1–C6, [prior art 4.2](docs/research/prior-art.md)) to adopt, after the user
  finishes reviewing other repos.
- Rule for promoting a fallback to a standalone registered skill (e.g.
  `/tientien-explain`): proposed trigger is direct use requested more than
  once or logged in `friction.md`; not decided.
- OpenSpec, BMAD principles in section 4 are from memory; read their
  sources before adopting more from them. (Spec Kit was read 2026-12-10;
  its `clarify` and `converge` steps were read only in part.)
- Codex passing `$tientien-mode team ...` arguments like Claude Code's
  `$ARGUMENTS`: unverified.
- Codex ignoring `disable-model-invocation` (it reads
  `allow_implicit_invocation` in `agents/openai.yaml`): from Codex docs,
  not yet tried.
- R30 thresholds (3 and 10 files): in use since 2026-12-16 (user); revisit
  after real use.

## 10. Known defects

Execution state, not product truth (P16, R51): open defects from the
2026-12-10 review and later, with what fixes each, are tracked in
[`docs/plans/active/known-defects.md`](docs/plans/active/known-defects.md)
(D1–D8 and D13 fixed in v0.1.1,
[`docs/plans/completed/v0.1.1-fixes.md`](docs/plans/completed/v0.1.1-fixes.md)).
IDs never change; a fixed defect is removed from that list.
