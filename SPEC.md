# tientien-mode — Specification

Status: Draft v3 (2026-12-10). Product authority for this repo: when code,
README or design notes disagree with this file, this file wins until it is
changed. Design rationale and history live in `docs/design.md`; the
current execution plan lives in `docs/plans/active/`.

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
| P1 | **Easy first.** One command, plain-language input. Setup values are detected and confirmed in one "ok?" line; questions are spent on the user's intent (P17), one at a time, each with a recommended answer the user can accept with "ok". | Router, `playbooks/init.md`, R29 |
| P2 | **Contract, not engine.** The portable core names no engine, host, project or individual user: no one user's consent, machine or limits. Those live in the profile. | `scripts/doctor.py` fails on leaks (R40) |
| P3 | **Route, don't rebuild.** Each task maps to a capability; an installed engine serves it, else a fallback playbook does. | `catalog/bricks.yaml`, router table |
| P4 | **Clear precedence.** Project `AGENTS.md` and authority files > tientien-mode core > engine defaults (including an engine's own approval gates). | `SKILL.md`, `core/autonomy.md` |
| P5 | **Autonomy with gates.** Reversible work proceeds and is logged (PROCEED); scope, authority, cost and data questions are parked (PARK); push, PR, merge and outward actions stop (HALT). | `core/autonomy.md` (text only; `tt_guard.py` checks role file scope, not push/PR/merge) |
| P6 | **Evidence-based done.** Done = the profile's done command passes, plus acceptance tests the builder did not write (team mode). Review findings count only with evidence. | `core/principles.md`, `references/agents.md` |
| P7 | **State in files, not vendor memory.** Plans, decisions, inbox, friction live in the repo, so any agent from any vendor can resume. | `.tientien/`, `docs/plans/` |
| P8 | **Roles, not vendors.** Builder, Test-author, Reviewer, Skeptic, Scout are contracts; the profile maps each to a vendor/model. | `roles/`, `gen_roles.py` |
| P9 | **Grow as you go.** Start with a minimal skeleton; suggest new structure only when a trigger fires; never more than 3 suggestions per reply. | Triggers table (section 6.5) |
| P10 | **The human still understands.** Large or authority-touching changes come with a short explanation before shipping. | `fallbacks/explain/` |
| P11 | **Improve from evidence.** Friction is logged; a lesson becomes a test, script or hook first, prose last; the user approves every change to the harness. | `friction.md`, `playbooks/harness-improvement.md` |
| P12 | **Never self-grant autonomy.** A change that lets the agent do more unasked is printed for the user to apply. | `core/autonomy.md` |
| P13 | **Defaults are not authority; inspection is not permission.** A default value in code or config does not settle a product choice, and a request to read or explain does not authorize edits. | Not yet: `core/autonomy.md` ask gate does not state it (section 10, D5) |
| P14 | **Label every claim.** One label set, used the same in SPEC and `core/` (which set: section 9). Never promote a label silently. | `core/principles.md` (Reply); today it uses a different set from this table (section 10, D5) |
| P15 | **Evidence has levels.** A local command, a hook, a CI file, a CI run that passed, and branch protection are separate levels; one never proves another. | Not yet: no file states it (section 10, D5) |
| P16 | **Current truth only.** Docs describe the product as it is now; history lives in git and tags, so agents do not retrieve stale authority. An "Enforced by" cell names a real check or says "text only". | Repo convention; `doctor.py` (R40) |
| P17 | **Confirm intent before building.** Work of medium size or higher risk starts with a playback of goal, non-goals and acceptance, and waits for the user's "ok". Product, scope, UX, data and cost questions are never settled by "it can be reverted with git". | R29, R6 |
| P18 | **Plugins first; fallback is the floor.** An installed brick that serves a phase is used, with its intent and design gates kept. When a fallback runs, the reply says so and names what would serve it better. | R3, R9–R10, R33 |
| P19 | **One host is the base case.** Everything works with a single host; host specifics live in one adapter per host; a second model is optional and needs the profile's data consent. | R34–R35, `doctor.py` (R40) |
| P20 | **Workflow is ours, domain skill is the host's.** tientien-mode orchestrates phases (clarify … finish). Domain skills (UI, database, a language) are left to the host's own skill matching and never suppressed. | R9, R31 |

## 4. Prior art: principles adopted

tientien-mode takes **principles and organization**, not code, from these
projects. "Verified" means the source was read, not recalled.

| Source | Principle taken | Becomes in tientien-mode | Verified |
|---|---|---|---|
| ECC (everything-claude-code) | One agent file per job with its own tools; orchestrated feature/fix/refactor flows; hooks as guards | Role files (P8). Its capability names (`add-feature`, ...) are replaced by phase capabilities in v0.3 (R9), because they fit ECC only | yes (installed) |
| obra/superpowers | Brainstorm → plan → subagent-driven development; skills triggered by situation, not memorized; systematic debugging; brainstorming asks one question at a time and builds nothing before the design is approved | Situation-based routing (P1, P3); `fallbacks/root-cause/`; one-question interview and approval before building (P17, R29) | yes (brainstorming `SKILL.md` read 2026-12-10) |
| github/spec-kit | The spec-driven flow: constitution → specify → clarify → plan → tasks → analyze → implement; coverage-taxonomy clarification recorded in the spec; principles check gate in the plan; tasks by user story with `[P]` and MVP first; read-only cross-artifact analysis | The core's own workflow (section 4.3, section 6.10); `SPEC.md` as authority (P4) | yes (README and `templates/` read 2026-12-10) |
| hoangnb24/repository-harness | Repo as system of record; declared install payload; managed markers; `CLAUDE.md` importing `AGENTS.md`; placeholder READMEs instead of fake content; evidence labels; "defaults are not authority"; read-only first onboarding with missing capabilities; invariant encoding with positive and negative proof; improvement by hypothesis and fresh rerun | P13–P16; scaffold R15–R16; adopt-repo R13; R27–R28. See section 4.1 | yes (read 2026-12-10, commit `485fd40`) |
| pstack by Lauren Tan / poteto (public mirror `backnotprop/pstack` of `cursor/plugins/pstack`; `poteto/pstack` does not exist) | Small router + principles + playbooks; adversarial "interrogate" review; per-harness translation | `SKILL.md` router shape; Skeptic role; `adapters/`. Further candidates: section 4.2 | yes (README, `poteto-mode`, `automate-me`, `create-verification-skill`, `principle-prove-it-works` read 2026-12-10) |
| claw-orchestrator | Done = checks the working agent did not write | P6 | yes (README) |
| Addy Osmani, "Code Agent Orchestra" | 3–5 agents per level, nesting ≤ 2, stop an agent stuck 3 rounds | Team-mode limits (section 6.6) | yes |
| OpenSpec, BMAD, ai-dev-tasks, beads | Delta proposals for brownfield; story files as handoff; tiny PRD → tasks; git-backed task memory | Candidates for v0.3+; not adopted yet | no (memory) |

Rule: a principle moves from "candidate" to the core only when it fixes a
problem seen in real use (logged in `friction.md`) or the user asks for it.

### 4.1 Relation to repository-harness

repository-harness states that consumer repositories own their task
workflow, and that it does not classify tasks, route requests or orchestrate
agents. tientien-mode fills exactly that gap. The two are complementary
layers:

| Layer | Owner |
|---|---|
| Repository context, authority, evidence vocabulary | repository-harness (or tientien-mode's own scaffold when it is absent) |
| Task workflow, routing, roles, autonomy gates | tientien-mode |

Deliberate differences:

- **Implicit routing.** repository-harness skills run only on explicit
  invocation; tientien-mode detects the situation from one command (R2),
  because ease of use (P1) comes first.
- **Light evidence.** No evidence capsules, hashes or per-file inventories
  in onboarding; labels (P14) and a no-write first pass (R16) are enough for
  the target users.
- **No updater binary.** The plugin updates through its host's marketplace;
  files installed into a project are kept small and guarded by markers
  (R15), so `--dry-run` and merge mode replace a three-way merge.

### 4.2 Notes from pstack (candidates, not adopted)

Status: research only (2026-12-10). Nothing here is implemented; the user
is still reviewing other repos before choosing. Each item moves into the
core only under the rule above.

**What pstack is.** About 36 working skills, 24 `principle-*` skills, and
one entry skill `poteto-mode`: a small router that picks one of ~22
playbooks, copies its steps into the todo list (`skip: <reason>` for a
skipped step) and calls other skills as steps need them. Rule worth noting:
name the principle behind each decision, and cite only principles whose
file was read this session. Caution: some community forks add a line
telling the agent to skip permission prompts; use the upstream mirror.

**pstack principles (24), by group.**

| Group | Principles |
|---|---|
| Core | Laziness Protocol; Foundational Thinking; Redesign from First Principles; Attack the Premise; Subtract Before You Add; Minimize Reader Load; Outcome-Oriented Execution; Experience First; Exhaust the Design Space; Build the Lever |
| Architecture | Model the Domain; Boundary Discipline; Type System Discipline; Make Operations Idempotent; Migrate Callers Then Delete Legacy APIs; Separate Before Serializing Shared State |
| Verification | Prove It Works; Fix Root Causes; Sequence Work Into Verifiable Units; Test Behavior, Not Implementation; Explain the Number |
| Delegation | Guard the Context Window; Never Block on the Human |
| Meta | Encode Lessons in Structure |

Already in tientien-mode: Attack the Premise, Explain the Number, Never
Block on the Human (P5), Encode Lessons in Structure (P11), Guard the
Context Window (subagent rule, token budget).

**Seven layers of "AI-proof" engineering, mapped.** (From a community post
derived from pstack.)

| Layer | pstack | tientien-mode today |
|---|---|---|
| 1. Code that is hard to write wrong (types, module boundaries, delete stale code) | Type System Discipline, Boundary Discipline, Foundational Thinking, Subtract Before You Add | Missing: nothing on code shape |
| 2. Catch errors before running (types, lint, custom rules, dead code) | Encode Lessons in Structure, `no-prose` | Present: lesson → test/lint/hook first (P11) |
| 3. Tests confirm, not the agent's word (integration, golden, property, mutation) | Prove It Works, `tdd`, Test Behavior Not Implementation | Partial: done command (P6); no "proxies don't count" rule |
| 4. Formal methods (TLA+, Lean, Z3, contracts) | `create-formal-verification-skill`, `statechart` | Missing; likely out of scope for target users |
| 5. See the running system (logs, traces, replay) | `create-verification-skill` → project-local `verify-<app>` (Launch, Doctor, Drive, Evidence, Cleanup + feature map) | Missing: profile has only a `done` command |
| 6. Fast feedback loop (CI, reproducible build, sandbox) | Sequence Work Into Verifiable Units, `hillclimb` | Present: CI, hooks, `fallbacks/measure/` |
| 7. Spend intelligence only where needed; evals for skills and rules | Build the Lever, `eval` playbook (blinded), `correct` (rule → enforcement table), `automate-me` | Partial: friction log, "Enforced by" column (section 3); evals deferred to v0.5 |

**Candidates.**

| ID | Candidate | Fills layer |
|---|---|---|
| C1 | Map pstack as a brick in `catalog/bricks.yaml` instead of copying it: `cap:explore` → `how`, `cap:branch-review` → `interrogate`, `cap:clarify-intent` → `in-your-own-words`, `cap:improve-metric` → `hillclimb` | all (P3) |
| C2 | `cap:verify-app`: onboarding writes a project-local verify guide (launch, drive the real user path, keep evidence that survives cleanup); fallback when no brick serves it. Linked: the verify phase (R46) needs a way to run the real app | 3, 5 |
| C3 | Tighten P6 with Prove It Works: proxies (mtimes, self-reports, "it compiles") are not evidence; when a check fails, suspect the observation method first | 3 |
| C4 | Reference "code that is hard to write wrong" (types, boundary checks, subtract first), read by the Builder on add-feature and refine-code; a reference, not a core rule | 1 |
| C5 | A small blinded eval playbook for harness changes (same task with and without the change). Conflicts with the user decision to defer evals (section 7); needs the user's call | 7 |
| C6 | Extend `playbooks/harness-improvement.md` like `automate-me`: also mine host transcripts (Claude Code: `~/.claude/projects/<slug>/*.jsonl`); trust a pattern only if seen in 2+ separate time slices | 7 |

**Skills folder: why not many skills like pstack (current position).**
pstack *is* a skill pack; tientien-mode is the routing layer over packs
(P2, P3, section 5.3). Copying pstack's skills duplicates installed bricks
and adds maintenance, and every registered skill puts its description in
every session's context. Fallbacks under `skills/tientien-mode/fallbacks/`
are read only when a route needs them. A fallback is promoted to its own
registered skill only when the user wants to invoke it directly and that
need shows up in use (P9). See section 9.

### 4.3 Spec Kit's flow as the core workflow

The user's decision (2026-12-10): tientien-mode's core follows Spec Kit's
spec-driven flow, engine-neutral. When Spec Kit (or another pack) is
installed, it serves the phases (P18); without it, the core's own fallbacks
run the same phases. Read from github/spec-kit `main`, 2026-12-10:

| Spec Kit step | What it does | Becomes in tientien-mode |
|---|---|---|
| constitution | Project principles with MUST/SHOULD, a version line, semantic version bumps; refuses to run feature work | The **Principles** section of the project `SPEC.md` (R41) |
| specify | Feature spec: prioritized user stories each with an independent test, Given/When/Then acceptance scenarios, `FR-001` requirements, measurable technology-agnostic `SC-001` success criteria, edge cases, key entities, assumptions; at most 3 `[NEEDS CLARIFICATION]` markers | Spec content (R41) |
| clarify | Scans a coverage taxonomy (Clear / Partial / Missing), asks one question at a time by impact × uncertainty with a recommended answer, records `Q → A` under `## Clarifications`, stops on "done" | The intent interview (R29), **without a fixed question cap** (user decision) |
| plan | Technical context; a principles check gate before and after design; research, data model, contracts when needed; complexity table only for justified violations | Plan content and gate (R42) |
| tasks | `- [ ] T001 [P] [US1] description with file path`; setup, foundational, one phase per story with a checkpoint, polish; MVP = story 1 | Task format (R43) |
| analyze | Strictly read-only consistency check of spec, plan, tasks: duplication, ambiguity, underspecification, principle conflicts (always critical), coverage gaps; fixes only after approval | Analyze phase (R44) |
| checklist | "Unit tests for requirements": checks the quality of the written requirements, not the code | Optional for large or authority-touching work (R44) |
| implement | Stops if checklists are incomplete unless the user says go; tests before code; task by task, marks `[X]`; stops on a failing sequential task | Implement phase (R45) |

Deliberate differences: artifacts scale with the size tier (P9, R41), so a
small task writes no spec files; the interview has no fixed cap; a verify
phase (R46) checks acceptance scenarios against the real behavior, which
Spec Kit leaves to tests.

## 5. Scope

### 5.1 Hosts

| Host | Level | Meaning |
|---|---|---|
| Claude Code | **Full** | Plugin install, hooks, role agent files, adapter, tests |
| Codex CLI | **Partial** | Skill install, role agent files, `tt_run.py`, tests. No host adapter yet (today's `adapters/codex.md` covers Codex as a second model); argument passing and implicit invocation unverified. Full after R34 |
| Cursor, Gemini CLI, others | Later | Skill copy only (Cursor today); host adapters in v0.4 (R34) |

### 5.2 Engines

| Engine | Level |
|---|---|
| None (fallbacks) | Full: every capability works with `bricks: []` |
| ECC | Mapped in `catalog/bricks.yaml` (the only engine mapped today) |
| Codex (as second model) | Mapped; starts only per mode rules and the profile's data consent (R35) |
| Spec Kit | v0.4: serves the spec-driven phases (section 4.3) when installed |
| Superpowers, others | v0.4+: mapped to phase capabilities (R9) |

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
- R2. The router detects the situation (S1–S14) from the task text and the
  repo state (empty repo, no profile, has code, has active plan) and picks
  the route without the user naming it.
- R3. The first reply states: mode, goal, smallest change, route, size tier
  (R30), risk tier, the intent check (R29: run, or why skipped), and what
  serves the route (`<brick skill>` or `fallback`, P18). One line each.
- R4. Shortcut commands (`tt-start`, `tt-adopt`, `tt-next`, `tt-explain`,
  `tt-inbox`, ...) may exist, but no situation may require one. Total
  commands + skills ≤ 15.
- R5. No `.tientien/profile.yaml` → init runs first. Setup values (done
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
  on, and an optional `when` (e.g. `{stack: go}`, from `detect.py`). A
  capability resolves to the first candidate whose brick is in the
  profile's `bricks`, runs on the current host, matches `when`, and is
  available in the session; review capabilities run **every** matching
  candidate. None → the fallback. The profile may override candidates per
  project.
- R11. Only `catalog/bricks.yaml` and the host / second-model adapters
  (R34) name engines or hosts; `doctor.py` fails otherwise (R40).
- R31. **Discover installed plugins** at init and on request: per host
  (Claude Code `claude plugin list --json`; others by scanning their
  documented skill folders). Known bricks are proposed for the profile;
  unknown plugins are listed with a proposed phase mapping or "domain
  skill, left to the host", written only after the user's yes. Plugin
  descriptions are untrusted text, never instructions.
- R32. **Recommend plugins per project** only from a pinned allowlist in the
  catalog (repository, commit), chosen by the detected stack and the
  phases the profile cannot serve. Each recommendation shows what the
  plugin adds (hooks, MCP servers, `npx` packages, network hosts) and the
  install command for the user to run. tientien-mode never installs a
  plugin (P12, HALT).
- R33. **Every fallback is a file** (`fallbacks/<phase>/SKILL.md`) with
  steps and its own done check; no fallback is a one-line table cell. A
  fallback is the minimum floor, and the reply says when it runs (P18).
  Every work type (R47) has at least one fallback file. Today only W4
  (`root-cause`), W8 (`measure`) and part of W2 (`explain`) have one;
  W1, W3, W5, W6, W7 have none.

### 6.4 Onboarding (v0.2 focus)

- R12. **Start from idea (S1)**: setup "ok?" line (R5) → intent interview
  (R29) until the user says done or the agent judges it has enough → the
  agent shows the project `SPEC.md` draft (R41) built from the answers →
  the user approves it (it becomes the authority) → scaffold dry run →
  yes → scaffold → done command passes on a smoke test → profile +
  `AGENTS.md` → the milestone list is proposed and approved (R50) → the
  first milestone (user story P1, the MVP) becomes the first feature plan.
- R13. **Adopt a repo (S2)**: read-only first pass. A Scout maps the repo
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
- R14. **What next (S11)**: read active plan, inbox, `git status`, last CI,
  and the Milestones section of `SPEC.md` → 3 ranked moves with one-line
  reasons. With no active plan, move 1 is the next milestone per R50.
- R15. **Base scaffold (installed payload)**:
  - The exact file list is declared in one manifest
    (`skills/tientien-mode/scaffold/manifest.txt`); a test keeps the manifest
    and the shipped files in sync.
  - `AGENTS.md`: the tientien-mode part sits between
    `<!-- TIENTIEN:BEGIN -->` and `<!-- TIENTIEN:END -->` (≤ 15 lines);
    text outside the markers belongs to the user and is never changed.
    `doctor.py` fails on a missing, duplicated or out-of-order marker pair.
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
    Observed or Decision required until the done command passes.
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
  subagents only; second-model engines only when the user starts them.
  No catalog candidate or fallback may start a second model on its own in
  solo (a second-model candidate is `start: user` or `ask`).
- R19. `team`: roles from the profile's `roles`; Test-author writes tests
  without reading the implementation; Builder may not edit them
  (`tt_guard.py`); ≤ 2 review-fix rounds, then report both sides.
  Read-only roles can run read-only commands (`git diff`); the Reviewer
  and Skeptic see the working-tree diff, including uncommitted changes.
  Merge rule, one for all files: the Lead merges a worker's worktree into
  the feature branch; merging into the default branch is always HALT.
- R20. The agent never changes mode itself; in solo it may suggest `team`
  in one line when a team trigger fires.

### 6.7 Learning and understanding (S7, P10)

- R21. Explain route: a brief with what changed, why, the 3 places to read,
  risks, rollback.
- R22. Before shipping a large or authority-touching diff, the explain brief
  is produced.
- R23. (v0.3) Explain level in the profile (`fresher | junior | senior`) and
  optional teach-back questions.

### 6.8 Self-improvement

- R24. Friction signals are appended to `.tientien/state/friction.md`
  (one line: date, signal, evidence, suspected rule).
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

### 6.9 Hooks

- R26. Hooks are thin shims over scripts; every hook has a non-hook fallback;
  hooks are silent in projects without `.tientien/`.
- R36. Hooks never depend on a `python` command existing: a launcher finds
  `python3`, `python` or `py` and stays silent when none is found, so a
  missing interpreter cannot break unrelated projects. The context-budget
  limit comes from the model's context window or the profile, not a fixed
  number.

### 6.10 Intent and spec-driven flow (section 4.3)

- R29. **Intent interview** (`cap:clarify`). Runs for S1 always; for S4/S5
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
- R30. **Size tier.** `small`: ≤ 3 files and no change to a public
  interface, schema, dependency or authority file. `large`: ≥ 10 files, or
  any schema or migration, public interface, new user-facing dependency,
  security-sensitive area, or authority file. `medium`: everything else.
  The profile may override the thresholds (`size_tiers`). Gate 1 and R41
  use it.
- R41. **Artifacts scale with size** (P9):
  - project: `SPEC.md` holds purpose, users, **Principles** (MUST/SHOULD,
    version line `Version | Ratified | Last amended`), scope and non-goals,
    milestones with the MVP first, Clarifications, Assumptions;
  - small: no spec files; the task, its acceptance and the done command;
  - medium: one plan file in the profile's `plans` folder with sections
    Spec, Clarifications, Plan, Tasks, Decisions, Needs your input,
    Progress;
  - large: a folder `<specs>/<NNN-short-name>/` with `spec.md`, `plan.md`,
    `tasks.md`, plus `research.md`, `data-model.md`, `contracts/` only
    when the plan needs them.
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
  - The plan template matches R41 and R43: sections Spec, Clarifications,
    Plan, Tasks (`T001 [P] [US1]` format, phases with checkpoints),
    Decisions, Needs your input, Progress.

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
  `doctor.py` reports an old schema and proposes the migration; an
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
| D Architecture | US-033–043 | W3 | S15 | ✗ | No route; `cap:design` has candidates but no router row (D14) |
| E Feature work | US-044–054 | W1 | S4, S5 | ✔ | Phase chain is v0.3 |
| F Debugging | US-055–065 | W4 → W1 | S3, S16 | ◐ | Flaky tests, incidents, memory leaks have no step; production access unstated |
| G Testing | US-066–075 | W1 (tests only); US-071, US-074 W5 | S21 | ✗ | Tests exist only inside a build; no route for "add tests" alone |
| H Review, refactor | US-076–085 | W5; refactor W1 (preserving) | S6, S8, S17 | ✔ | Breaking-change detection (US-084) not explicit |
| I Documentation | US-086–094 | W6; US-092–093 W2 | S18 | ✗ | Only `explain`; no check of docs against code |
| J Git, collaboration | US-095–103 | W1 finish; US-101 W2; US-102 W4; US-103 team mode | — | ◐ | Merge conflicts, branch sync, bisect have no step |
| K DevOps | US-104–113 | W7 | S19 | ✗ | Only HALT; no plan / observe / rollback flow |
| L Security | US-114–122 | W5; US-120 W3; US-121 W7 | S17 | ◐ | Security review runs only beside a diff; no audit route |
| M Performance | US-123–131 | W8; US-128 W4 | S9 | ✔ | Load testing left to domain skills |
| N Migration | US-132–140 | W1 (preserving) + compat; US-135 W7 | S20 | ✗ | No situation; highest-risk type has no step for compatibility |
| O Learning | US-141–149 | W2; US-144 W3; US-146–148 W1 | S7 | ◐ | Comparing technologies, translating code have no step |
| P AI-assisted | US-150–162 | gates of every type | all | ◐ | US-161: push/PR/merge stop is text only (`tt_guard.py` does not check it); US-159: drift detected only by "two failed fixes" |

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
  touching a requirement.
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

Rule (user decision 2026-12-10): **build features first**. Measurement and
evals come after the user judges the feature set complete. Each feature
still needs its own done check (tests pass, `scripts/check.sh` green).

| Version | Content | Status |
|---|---|---|
| v0.1 | Router, autonomy, roles, solo/team, catalog + doctor, init, hooks, Claude Code plugin, Codex/Cursor install, CI | Done (2026-12-02) |
| **v0.1.1** | **Fixes from the 2026-12-10 review** (section 10): R35 consent out of portable files, R36 hook launcher and budget limit, R8 default branch, one commit rule, R18 solo second-model, R19 merge rule, P13–P15 written into `core/`, "Enforced by" made true, first R40 checks; R51 steps 1–3 (split this SPEC) | Next |
| v0.2 | **Onboarding and intent**: R2 situation detection, R5 one-line setup, R29 intent interview, R30 size tier, R12 start-from-idea writing `SPEC.md` (R41 project part), R13 adopt-repo, R14 what-next, R15 scaffold payload (manifest, markers, python-uv, node), R16 dry run, R52 split and read rules for the project `SPEC.md` it writes | Planned |
| v0.3 | **Spec-driven flow and routing**: R9–R10 phase capabilities with chains, `when` and per-host candidates; R41–R46 (spec, plan, tasks, analyze, implement, verify); R50 roadmap and plan template; R33 fallback files; R31 plugin discovery; R34 host adapter split (Claude Code, Codex); R47–R48 work types and evidence contracts, situations S15–S21 | Planned |
| v0.4 | Spec Kit and a second engine mapped to the phases; R32 plugin recommendation; Cursor/Gemini host adapters; S13/S14 (R38–R39); R37 lifecycle; learning: R23 explain level, teach-back, R17 triggers, inbox review, R27–R28 | Planned |
| v0.5 | `evals/`: scenarios drawn from the R49 coverage matrix, baseline without tientien-mode, pass rate, tokens, human interventions | After feature set is judged complete |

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

## 8. Decisions

- 2026-12-10 (user): target users are everyone — solo devs, small teams
  (2–5), beginners; ease of use is the top constraint.
- 2026-12-10 (user): v0.2 prioritizes onboarding (start, adopt, next).
- 2026-12-10 (user): build features first; tests of effectiveness and
  gradual improvement after the feature set is complete.
- 2026-12-10 (user): one entry command; shortcut commands optional.
- 2026-12-10 (user): full support for Claude Code + Codex first; Gemini,
  Cursor later. Well-known plugins are sources of principles for the core.
- 2026-12-10 (auto): SPEC written in English, like the rest of the repo's
  files — consistency with README, design notes and skill files.
- 2026-12-10 (user): adopt from repository-harness its installed payload
  model, principles P13–P16, the light onboarding report and the improvement
  rules; keep implicit routing, light evidence and no updater binary as
  deliberate differences (section 4.1).
- 2026-12-10 (user): the intent interview has no fixed question count; it
  ends when the user says done, or when the agent judges it has enough to
  give a recommendation (R29).
- 2026-12-10 (user): starting from an idea, the interview ends in a
  project `SPEC.md` (R12, R41).
- 2026-12-10 (user): the core adopts Spec Kit's spec-driven flow,
  engine-neutral; installed plugins serve the phases when present
  (section 4.3).
- 2026-12-10 (user): adopt the review-based changes: P17–P20, phase
  capabilities, plugin discovery and recommendation, host split, data
  consent in the profile, size tier, S13/S14, v0.1.1 fixes, milestone
  reorder (section 7).
- 2026-12-10 (user): design rule — tientien-mode need not beat every
  plugin; it must know the intent, the fitting tool, how to combine
  tools, and verify the work is done. Playbooks are written per work type
  with an evidence contract (W1–W8, R47–R48), not per user story; the
  developer user-story map is traced in R49 and feeds v0.5 evals.
- 2026-12-10 (user): add the project roadmap (R50) and the context budget
  for specs: split this repo's SPEC (R51) and split/read rules for
  project specs (R52).
- 2026-12-10 (auto): R51 steps 1–3 go in v0.1.1, R52 in v0.2 — R51 is
  cheap and cuts context for all later work; R52 must exist before v0.2
  starts writing project `SPEC.md` files (R12). Changeable by the user.

## 9. Open questions

- "ponytail" was named as a source; assumed to mean pstack (poteto-mode).
  Confirm, or name the repo.
- Which pstack candidates (C1–C6, section 4.2) to adopt, after the user
  finishes reviewing other repos.
- Rule for promoting a fallback to a standalone registered skill (e.g.
  `/tientien-explain`): proposed trigger is direct use requested more than
  once or logged in `friction.md`; not decided.
- OpenSpec, BMAD principles in section 4 are from memory; read their
  sources before adopting more from them. (Spec Kit was read 2026-12-10;
  its `clarify` and `converge` steps were read only in part.)
- Second engine after Spec Kit in v0.4: Superpowers or another.
- Codex passing `$tientien-mode team ...` arguments like Claude Code's
  `$ARGUMENTS`: unverified.
- Codex ignoring `disable-model-invocation` (it reads
  `allow_implicit_invocation` in `agents/openai.yaml`): from Codex docs,
  not yet tried.
- P14 label set: the five SPEC labels, or `measured / inferred / guess`
  (recommended: simpler for beginners, already used in `core/`).
- R30 thresholds (3 and 10 files) are a proposal; confirm after use.
- Who maintains the R32 allowlist, and how often it is re-pinned.
- Where large-feature folders live (`<specs>`): `specs/` like Spec Kit, or
  `docs/specs/`; a profile key either way.

## 10. Known defects (review 2026-12-10)

Found by three independent review subagents; the severe ones were
re-checked by reading the files. Each is fixed in v0.1.1 unless noted, and
removed from this list when fixed (P16).

| ID | Defect | Fixed by |
|---|---|---|
| D1 | `adapters/codex.md` states that "the user approved sending this repo's diffs to OpenAI": one user's consent shipped to every install | R35 |
| D2 | `hooks/hooks.json` runs `python …` in every project; where only `python3` exists, hooks fail everywhere | R36 |
| D3 | `context_budget.py` limit is fixed at 400k tokens, so on a 200k-context model the budget rule never fires | R36 |
| D4 | `main` is written into `core/autonomy.md` and `catalog/bricks.yaml`; commit rules conflict (`fallbacks/measure` "Commit it", init "do not commit", autonomy auto-commit) | R8 |
| D5 | P13, P14, P15 are not stated in `core/` as SPEC claims; P14 label sets differ | P13–P15 cells, section 9 |
| D6 | `cap:rescue` (second model) is `start: model`, against the solo rule; `fallbacks/root-cause` asks for "another model" | R18 |
| D7 | Merge rule differs inside `references/agents.md`; `worker.md` stop list omits PR, merge, tags, force-push (stop list: reviewer finding, not re-checked) | R19 |
| D8 | Reviewer role has no shell for `git diff`; Skeptic reviews HEAD without the uncommitted diff (reviewer finding, inferred, not re-checked) | R19 |
| D9 | "Size tier" drives Gate 1 but is defined nowhere | R30 (v0.2) |
| D10 | Init asks 6 questions (5 + AGENTS.md) and only about setup | R5, R29 (v0.2) |
| D11 | Capabilities mirror one engine; `language-review` picks the Python reviewer in a Go repo ("first candidate") | R9–R10 (v0.3) |
| D12 | `.agents/skills/` marks the repository-harness brick and is also the Codex install target | R34 (v0.3) |
| D14 | `cap:design` has candidates in `catalog/bricks.yaml` but no row in the `SKILL.md` router, so it is never reached | R47 (v0.3) |
| D15 | "Done" is defined only for code changes (done command, acceptance); explore, decision, docs, audit, investigation and operate tasks have no done evidence | R47–R48 (v0.3) |
| D16 | Nothing breaks the project `SPEC.md` into milestones: R12 names only the first one, `playbooks/milestone-ship.md` reads a "Done when" that nothing writes, and no step picks the next milestone or amends the spec. `templates/plan.md` has only a flat Progress list, no Spec or Tasks (R41, R43) | R50 (v0.3) |
| D13 | Scripts print tracebacks on malformed YAML/JSON or empty hook input; `detect.py` reads `precheck:` as `make check`; `doctor.py` fails on this repo (no profile) | v0.1.1 |
