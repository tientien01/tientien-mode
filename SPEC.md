# tientien-mode — Specification

Status: Draft v1 (2026-12-10). Product authority for this repo: when code,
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

Philosophy: **don't reinvent the wheel — integrate, orchestrate, improve.**
The well-known plugins are used two ways: as **sources of principles** that
define tientien-mode's own core (section 4), and, when installed, as
**engines** the router delegates to (section 6.3).

## 2. Users and situations

**Anyone who works with a coding agent**: a solo developer, a small team
(2–5 people sharing one repo profile), or a beginner who does not know where
to start. Ease of use is the first design constraint (section 3, P1).

Situations tientien-mode must handle from one entry point:

| # | Situation | User says something like |
|---|---|---|
| S1 | Start from an idea, empty repo | "I want to build X" |
| S2 | Join or adopt an existing repo | "I just cloned this, what is it, where do I start?" |
| S3 | Fix a bug | "X is broken" |
| S4 | Add a feature | "Add X" |
| S5 | Change existing behavior | "X should do Y instead" |
| S6 | Refactor | "Clean up X, keep behavior" |
| S7 | Learn / understand code | "How does X work?", "Explain this diff" |
| S8 | Review before merge | "Review my branch" |
| S9 | Improve a metric | "Make X faster / more accurate" |
| S10 | Resume earlier work | "Continue where we left off" |
| S11 | Don't know what's next | "What should I do now?" |
| S12 | Agent keeps making the same mistake | "Stop doing X" / "improve the harness" |

## 3. Core principles

These define the core. Each one names where it is enforced; a principle with
no enforcement is a wish, not a rule.

| ID | Principle | Enforced by |
|---|---|---|
| P1 | **Easy first.** One command, plain-language input, at most 5 questions per setup, each with a recommended answer the user can accept with "ok". | Router, `playbooks/init.md` |
| P2 | **Contract, not engine.** The portable core names no engine, host or project. | `scripts/doctor.py` fails on leaks |
| P3 | **Route, don't rebuild.** Each task maps to a capability; an installed engine serves it, else a fallback playbook does. | `catalog/bricks.yaml`, router table |
| P4 | **Clear precedence.** Project `AGENTS.md` and authority files > tientien-mode core > engine defaults (including an engine's own approval gates). | `SKILL.md`, `core/autonomy.md` |
| P5 | **Autonomy with gates.** Reversible work proceeds and is logged (PROCEED); scope, authority, cost and data questions are parked (PARK); push, PR, merge and outward actions stop (HALT). | `core/autonomy.md`, `tt_guard.py` |
| P6 | **Evidence-based done.** Done = the profile's done command passes, plus acceptance tests the builder did not write (team mode). Review findings count only with evidence. | `core/principles.md`, `references/agents.md` |
| P7 | **State in files, not vendor memory.** Plans, decisions, inbox, friction live in the repo, so any agent from any vendor can resume. | `.tientien/`, `docs/plans/` |
| P8 | **Roles, not vendors.** Builder, Test-author, Reviewer, Skeptic, Scout are contracts; the profile maps each to a vendor/model. | `roles/`, `gen_roles.py` |
| P9 | **Grow as you go.** Start with a minimal skeleton; suggest new structure only when a trigger fires; never more than 3 suggestions per reply. | Triggers table (section 6.5) |
| P10 | **The human still understands.** Large or authority-touching changes come with a short explanation before shipping. | `fallbacks/explain/` |
| P11 | **Improve from evidence.** Friction is logged; a lesson becomes a test, script or hook first, prose last; the user approves every change to the harness. | `friction.md`, `playbooks/harness-improvement.md` |
| P12 | **Never self-grant autonomy.** A change that lets the agent do more unasked is printed for the user to apply. | `core/autonomy.md` |

## 4. Prior art: principles adopted

tientien-mode takes **principles and organization**, not code, from these
projects. "Verified" means the source was read, not recalled.

| Source | Principle taken | Becomes in tientien-mode | Verified |
|---|---|---|---|
| ECC (everything-claude-code) | One agent file per job with its own tools; orchestrated feature/fix/refactor flows; hooks as guards | Role files (P8); capability names `add-feature`, `fix-defect`, `change-feature`, `refine-code` | yes (installed) |
| obra/superpowers | Brainstorm → plan → subagent-driven development; skills triggered by situation, not memorized; systematic debugging | Situation-based routing (P1, P3); `fallbacks/root-cause/` | yes |
| github/spec-kit | Spec → plan → tasks; a project "constitution"; agent-agnostic commands | `SPEC.md` as authority (P4); onboarding S1 (section 6.4) | no (memory) |
| hoangnb24/repository-harness | Docs-first repo onboarding, progressive disclosure, a base skeleton every repo shares | Base scaffold; adopt-repo S2 | yes (in use) |
| poteto/pstack (poteto-mode) | Small router + principles + playbooks; adversarial "interrogate" review; per-harness translation | `SKILL.md` router shape; Skeptic role; `adapters/` | yes (README) |
| claw-orchestrator | Done = checks the working agent did not write | P6 | yes (README) |
| Addy Osmani, "Code Agent Orchestra" | 3–5 agents per level, nesting ≤ 2, stop an agent stuck 3 rounds | Team-mode limits (section 6.6) | yes |
| OpenSpec, BMAD, ai-dev-tasks, beads | Delta proposals for brownfield; story files as handoff; tiny PRD → tasks; git-backed task memory | Candidates for v0.3+; not adopted yet | no (memory) |

Rule: a principle moves from "candidate" to the core only when it fixes a
problem seen in real use (logged in `friction.md`) or the user asks for it.

## 5. Scope

### 5.1 Hosts

| Host | Level | Meaning |
|---|---|---|
| Claude Code | **Full** | Plugin install, hooks, role agent files, adapter, tests |
| Codex CLI | **Full** | Skill install, role agent files, `tt_run.py`, adapter, tests |
| Cursor, Gemini CLI, others | Later | Skill copy only (Cursor today); adapters after v0.2 |

### 5.2 Engines

| Engine | Level |
|---|---|
| None (fallbacks) | Full: every capability works with `bricks: []` |
| ECC | Mapped in `catalog/bricks.yaml` |
| Codex (as second model) | Mapped; starts only per mode rules |
| Superpowers, Spec Kit, others | Later: mapped when onboarding is done |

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
- R2. The router detects the situation (S1–S12) from the task text and the
  repo state (empty repo, no profile, has code, has active plan) and picks
  the route without the user naming it.
- R3. The first reply states: mode, goal, smallest change, route, size tier,
  risk tier. One line each.
- R4. Shortcut commands (`tt-start`, `tt-adopt`, `tt-next`, `tt-explain`,
  `tt-inbox`, ...) may exist, but no situation may require one. Total
  commands + skills ≤ 15.
- R5. No `.tientien/profile.yaml` → init runs first (≤ 5 questions, each with
  a recommended answer), unless the user's task itself sets a tighter
  question budget.

### 6.2 Autonomy

- R6. PROCEED / PARK / HALT and the ask gate per `core/autonomy.md`.
- R7. Every auto decision is logged in the active plan's `## Decisions` as
  `YYYY-MM-DD (auto): choice — reason`.
- R8. Commits only on a feature branch, after the done command passes, one
  logical step per commit. Never on `main`.

### 6.3 Routing and engines

- R9. Each router row names a capability (`cap:<id>`) and a fallback.
- R10. A capability resolves to the first candidate whose brick is in the
  profile's `bricks` and is available in the session; else the fallback.
- R11. Only `catalog/bricks.yaml` and `adapters/` name engines or hosts;
  `doctor.py` fails otherwise.

### 6.4 Onboarding (v0.2 focus)

- R12. **Start from idea (S1)**: ≤ 5 questions → 1-page brief → `SPEC.md`
  skeleton with milestones → base scaffold → done command passes on a smoke
  test → profile + `AGENTS.md`.
- R13. **Adopt a repo (S2)**: read-only Scout maps the repo and runs its
  tests → health report (stack, how to run, test status, risks) → 3 next
  moves ranked by value and risk → profile.
- R14. **What next (S11)**: read active plan, inbox, `git status`, last CI →
  3 ranked moves with one-line reasons.
- R15. **Base scaffold**: `AGENTS.md`, `README.md`, `SPEC.md`,
  `docs/{decisions,plans/active,plans/completed}/`, `scripts/check.sh` (or
  stack equivalent), one passing test, `.tientien/profile.yaml`,
  `.gitignore` with `.env*`. A stack adapter (python-uv, node first) fills
  only the done command, package file and test runner.
- R16. Onboarding writes files only after the user says yes to the summary,
  unless the profile turns on auto-scaffold.

### 6.5 Grow-as-you-go triggers

- R17. When a trigger fires (lasting decision, multi-session work, SPEC past
  one screen, same mistake twice, repeated procedure, a metric matters,
  second contributor), the agent suggests the matching artifact at the end
  of its reply (≤ 3). Declines are recorded and not repeated.

### 6.6 Modes and roles

- R18. `solo` (default): one agent plays every role; read-only Scout
  subagents only; second-model engines only when the user starts them.
- R19. `team`: roles from the profile's `roles`; Test-author writes tests
  without reading the implementation; Builder may not edit them
  (`tt_guard.py`); ≤ 2 review-fix rounds, then report both sides.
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

### 6.9 Hooks

- R26. Hooks are thin shims over scripts; every hook has a non-hook fallback;
  hooks are silent in projects without `.tientien/`.

## 7. Milestones

Rule (user decision 2026-12-10): **build features first**. Measurement and
evals come after the user judges the feature set complete. Each feature
still needs its own done check (tests pass, `scripts/check.sh` green).

| Version | Content | Status |
|---|---|---|
| v0.1 | Router, autonomy, roles, solo/team, catalog + doctor, init, hooks, Claude Code plugin, Codex/Cursor install, CI | Done (2026-12-02) |
| **v0.2** | **Onboarding**: R2 situation detection, R12 start-from-idea, R13 adopt-repo, R14 what-next, R15 base scaffold (python-uv, node), R16 | Next |
| v0.3 | Learning: R23 explain level, teach-back; grow-as-you-go triggers R17; inbox review | Planned |
| v0.4 | Second engine (Superpowers or Spec Kit) mapped for ≥ 3 capabilities; Cursor/Gemini adapters | Planned |
| v0.5 | `evals/`: scenarios, baseline without tientien-mode, pass rate, tokens, human interventions | After feature set is judged complete |

### 7.1 Acceptance for v0.2

- A1. In an empty repo, `/tientien-mode I want to build <idea>` reaches a
  green done command with ≤ 5 questions and no other command typed.
- A2. In a cloned repo with code and no profile, `/tientien-mode` with no
  task produces a health report and 3 ranked moves without writing any file
  before the user's yes.
- A3. In a repo with an active plan, `/tientien-mode what next?` lists 3
  moves that reference the plan's open steps.
- A4. A1–A3 pass with `bricks: []` (no engine) on Claude Code and on Codex.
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

## 9. Open questions

- "ponytail" was named as a source; assumed to mean pstack (poteto-mode).
  Confirm, or name the repo.
- Spec Kit, OpenSpec, BMAD principles in section 4 are from memory; read
  their sources before adopting more from them.
- Which second engine first in v0.4: Superpowers or Spec Kit.
- Codex passing `$tientien-mode team ...` arguments like Claude Code's
  `$ARGUMENTS`: unverified.
