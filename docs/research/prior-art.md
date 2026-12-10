# Prior art: principles adopted

Research notes, not authority: moved out of `SPEC.md` section 4 on
2026-12-10 (R51). `SPEC.md` wins on any conflict; sections keep their
old numbers (4.1-4.3) so earlier references still read.

tientien-mode takes **principles and organization**, not code, from these
projects. "Verified" means the source was read, not recalled.

| Source | Principle taken | Becomes in tientien-mode | Verified |
|---|---|---|---|
| ECC (everything-claude-code) | One agent file per job with its own tools; orchestrated feature/fix/refactor flows; hooks as guards | Role files (P8). Its capability names (`add-feature`, ...) are replaced by phase capabilities in v0.3 (R9), because they fit ECC only | yes (installed) |
| obra/superpowers | Brainstorm → plan → subagent-driven development; skills triggered by situation, not memorized; systematic debugging; brainstorming asks one question at a time and builds nothing before the design is approved | Situation-based routing (P1, P3); `fallbacks/root-cause/`; one-question interview and approval before building (P17, R29) | yes (brainstorming `SKILL.md` read 2026-12-10) |
| github/spec-kit | The spec-driven flow: constitution → specify → clarify → plan → tasks → analyze → implement; coverage-taxonomy clarification recorded in the spec; principles check gate in the plan; tasks by user story with `[P]` and MVP first; read-only cross-artifact analysis | The core's own workflow (section 4.3, `SPEC.md` section 6.10); `SPEC.md` as authority (P4) | yes (README and `templates/` read 2026-12-10) |
| hoangnb24/repository-harness | Repo as system of record; declared install payload; managed markers; `CLAUDE.md` importing `AGENTS.md`; placeholder READMEs instead of fake content; evidence labels; "defaults are not authority"; read-only first onboarding with missing capabilities; invariant encoding with positive and negative proof; improvement by hypothesis and fresh rerun | P13–P16; scaffold R15–R16; adopt-repo R13; R27–R28. See section 4.1 | yes (read 2026-12-10, commit `485fd40`) |
| pstack by Lauren Tan / poteto (public mirror `backnotprop/pstack` of `cursor/plugins/pstack`; `poteto/pstack` does not exist) | Small router + principles + playbooks; adversarial "interrogate" review; per-harness translation | `SKILL.md` router shape; Skeptic role; `adapters/`. Further candidates: section 4.2 | yes (README, `poteto-mode`, `automate-me`, `create-verification-skill`, `principle-prove-it-works` read 2026-12-10) |
| claw-orchestrator | Done = checks the working agent did not write | P6 | yes (README) |
| Addy Osmani, "Code Agent Orchestra" | 3–5 agents per level, nesting ≤ 2, stop an agent stuck 3 rounds | Team-mode limits (`SPEC.md` section 6.6) | yes |
| OpenSpec, BMAD, ai-dev-tasks, beads | Delta proposals for brownfield; story files as handoff; tiny PRD → tasks; git-backed task memory | Candidates for v0.3+; not adopted yet | no (memory) |

Rule: a principle moves from "candidate" to the core only when it fixes a
problem seen in real use (logged in `friction.md`) or the user asks for it.

## 4.1 Relation to repository-harness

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

## 4.2 Notes from pstack (candidates, not adopted)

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
| 7. Spend intelligence only where needed; evals for skills and rules | Build the Lever, `eval` playbook (blinded), `correct` (rule → enforcement table), `automate-me` | Partial: friction log, "Enforced by" column (`SPEC.md` section 3); evals deferred to v0.5 |

**Candidates.**

| ID | Candidate | Fills layer |
|---|---|---|
| C1 | Map pstack as a brick in `catalog/bricks.yaml` instead of copying it: `cap:explore` → `how`, `cap:branch-review` → `interrogate`, `cap:clarify-intent` → `in-your-own-words`, `cap:improve-metric` → `hillclimb` | all (P3) |
| C2 | `cap:verify-app`: onboarding writes a project-local verify guide (launch, drive the real user path, keep evidence that survives cleanup); fallback when no brick serves it. Linked: the verify phase (R46) needs a way to run the real app | 3, 5 |
| C3 | Tighten P6 with Prove It Works: proxies (mtimes, self-reports, "it compiles") are not evidence; when a check fails, suspect the observation method first | 3 |
| C4 | Reference "code that is hard to write wrong" (types, boundary checks, subtract first), read by the Builder on add-feature and refine-code; a reference, not a core rule | 1 |
| C5 | A small blinded eval playbook for harness changes (same task with and without the change). Conflicts with the user decision to defer evals (`SPEC.md` section 7); needs the user's call | 7 |
| C6 | Extend `playbooks/harness-improvement.md` like `automate-me`: also mine host transcripts (Claude Code: `~/.claude/projects/<slug>/*.jsonl`); trust a pattern only if seen in 2+ separate time slices | 7 |

**Skills folder: why not many skills like pstack (current position).**
pstack *is* a skill pack; tientien-mode is the routing layer over packs
(P2, P3, `SPEC.md` section 5.3). Copying pstack's skills duplicates installed bricks
and adds maintenance, and every registered skill puts its description in
every session's context. Fallbacks under `skills/tientien-mode/fallbacks/`
are read only when a route needs them. A fallback is promoted to its own
registered skill only when the user wants to invoke it directly and that
need shows up in use (P9). See `SPEC.md` section 9.

## 4.3 Spec Kit's flow as the core workflow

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
