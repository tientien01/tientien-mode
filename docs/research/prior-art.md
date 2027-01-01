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

## 4.4 Packs read for v0.4 (engines as data)

Read 2026-12-17 from the sources, for the v0.4 plan's Phase B
(`docs/plans/completed/v0.4-engines-learning.md`). `verified` = read in the
source at the commit named; `inferred` = reasoned from it, not run.
Nothing below was installed or run on this machine.

**Spec Kit** — github/spec-kit, release `v1.5.1` (commit `76b80b5`,
2026-12-15); `main` at `3a826c9` (2026-12-16) differs only by one line of
`templates/commands/analyze.md`.

- Install (verified, `docs/installation.md`): `uv tool install
  specify-cli --from git+https://github.com/github/spec-kit.git@v1.5.1`,
  or PyPI `specify-cli`; needs Python 3.11+ and uv. Init:
  `specify init --here --integration claude` (or `codex`, …). `--ai` is
  gone (an old CLI fails on `--integration`); non-interactive runs default
  to the Copilot integration unless `--integration` is given.
- Shape on Claude Code (verified, `integrations/claude/__init__.py`):
  **skills, not commands** — `.claude/skills/speckit-<step>/SKILL.md`,
  invoked `/speckit-<step>`. Hosts in markdown-command mode still use
  `/speckit.<step>`. The plan's guess (`kind: command`,
  `.claude/commands/speckit.*.md`) was out of date.
- Steps (verified, `templates/commands/`): constitution, specify, clarify,
  plan, tasks, analyze, checklist, implement, **converge** (new since
  2026-12-10: compares code with the artifacts and appends the tasks
  still open; repeat implement + converge until "Converged").
- Artifacts (verified): features in `specs/<NNN-name>/`, constitution in
  `.specify/memory/constitution.md`, scripts in `.specify/scripts/<sh|
  powershell|python>/`, extension hooks in `.specify/extensions.yml`.
  Analyze treats the constitution as non-negotiable: conflicts are
  CRITICAL.
- Git (verified): branch creation is the **git extension**, opt-in since
  the upgrade note in `docs/upgrade.md`; core commands do not create
  branches, commit or push. The Claude integration can register event
  hooks in `.claude/settings.json` (`events_config_file`) — an R32
  "adds hooks" item when extensions use them.
- No `verify`, `review`, `finish` step: converge is the nearest to
  verify, but it compares code with artifacts, not acceptance scenarios
  run against the app (inferred), so this mode's verify still runs.

**Superpowers** — obra/superpowers at `22f0b46` (2026-11-03), the commit
the official Claude Code marketplace pins on this machine (verified,
`marketplace.json`); plugin `superpowers` version 7.0.2.

- Shape (verified): a plugin of skills; on Claude Code invoked as
  `superpowers:<skill>`. It adds one **SessionStart hook** (bash, via
  `hooks/run-hook.cmd`) that injects `using-superpowers`, which tells the
  agent to invoke a skill before any response; no MCP server, no `npx`
  package, no network host (verified: `hooks/hooks.json`, no `.mcp.json`).
- Phase skills and their own gates (verified, each `SKILL.md`):
  - `brainstorming` — approaches, then a design doc in
    `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md`, committed;
    HARD-GATE: nothing is built until the user approves it; then it hands
    off to `writing-plans` only. Serves clarify (and the spec content of
    specify, inferred).
  - `writing-plans` — plan in `docs/superpowers/plans/`, tasks with a
    commit step each; the user reviews the plan, then picks
    `subagent-driven-development` or `executing-plans`.
  - `executing-plans` — inline, task by task with
    `test-driven-development`, a ledger, commits per the plan's steps;
    stops only for irreversible, security-sensitive or outward actions
    (merge, push to a shared branch, publish).
  - `subagent-driven-development` — implementer subagents that **commit**,
    plus reviewer subagents. Conflicts with solo mode, where subagents are
    read-only (R18) (inferred): team mode only.
  - `systematic-debugging` → debug; `verification-before-completion` →
    verify (evidence before claims, run and see a fail first);
    `requesting-code-review` → review (a reviewer subagent on a SHA range).
  - `finishing-a-development-branch` — runs the tests, then a menu: merge
    into the base locally, push and open a PR, or keep; it **runs the
    merge or push itself** after the user's pick and writes no Done
    evidence or plan Result. It does not leave push and merge to this
    mode, so it does not serve `finish` (the plan's rule).
- Its commits (design doc, plan steps, per task) happen before this
  mode's done command runs: Gate 2 replaces them (P18 keeps intent and
  design gates, not commit gates).

Mapping (filled; replaces the plan's proposal):

| Phase | Spec Kit (`/speckit-<step>`) | Superpowers | Fallback |
|---|---|---|---|
| clarify | `speckit-clarify` | `brainstorming` | `fallbacks/clarify` |
| specify | `speckit-specify` | — (`brainstorming`'s design doc, inferred) | `fallbacks/specify` |
| plan | `speckit-plan` | `writing-plans` | `fallbacks/plan` |
| tasks | `speckit-tasks` | — (inside `writing-plans`) | `fallbacks/tasks` |
| analyze | `speckit-analyze` (+ `speckit-checklist`) | — | `fallbacks/analyze` |
| implement | `speckit-implement`, then `speckit-converge` | `executing-plans` + `test-driven-development`; team: `subagent-driven-development` | `fallbacks/implement` |
| debug | — | `systematic-debugging` | `fallbacks/debug` |
| verify | — | `verification-before-completion` | `fallbacks/verify` |
| review | — | `requesting-code-review` (beside other reviewers) | `fallbacks/review` |
| finish | — | — (runs merge/push itself) | `fallbacks/finish` |

## 4.5 Friction capture and self-improvement (v0.4.2)

Read 2026-12-21 for T002 of `docs/plans/completed/v0.4.2-friction-capture.md`
(the Backlog and Rejected items there cite these). `verified` = read in the
source at the version, commit or date named; `inferred` = reasoned from
it, not run. Nothing below was installed for this note or run.

**ECC continuous-learning-v2** — skill `metadata.version` 2.1.0 in plugin
`ecc` 2.2.3 (installed cache; `skills/continuous-learning-v2/`).

- Captures (verified, `hooks/observe.sh`): every tool call as
  `tool_start` / `tool_complete` JSONL, the response cut to 5000 chars;
  `observe.sh` has no prompt field, although the skill says it captures
  prompts.
- When (verified, `hooks/hooks.json`, `posttooluse-dispatcher.js`): a
  hook on PreToolUse and PostToolUse; a background Haiku observer, off by
  default (`config.json`, `enabled: false`), mines corrections, error
  resolutions and repeated workflows.
- Where (verified): `${XDG_DATA_HOME:-~/.local/share}/ecc-homunculus/
  projects/<hash>/observations.jsonl`, instincts beside it: outside the
  repo.
- Promotion (verified, `observer.md`, `instinct-cli.py`): confidence
  0.3–0.85 by count, +0.05 per confirmation, −0.02 per week of decay;
  `/evolve` clusters instincts into skills; project → global when seen in
  2+ projects at ≥ 0.8.
- Failure signal (verified): "Tool output contains error", read from the
  text, no exit-code field. It is not registered on PostToolUseFailure,
  so it likely never sees a failing Bash call, which the v0.4.2 U1 probe
  measured arrives only there (inferred).
- Relation to tientien-mode: confidence scores → backlog (two-repeat rule
  first); store outside the repo → rejected (P7).

**pstack `reflect`** — pstack 0.9.188 (installed cache).

- Captures (verified, `skills/reflect/SKILL.md`): post hoc, on "reflect";
  mines the whole transcript for corrections, discovered quirks, skipped
  checks and skills that should have fired.
- When (verified): on demand only; pstack's hooks are SessionStart and
  PreToolUse routing, with no capture hook.
- Promotion (verified): Accepted / Rejected / Backlog, then edits a copy
  of an existing skill after the user's approval; "what a lint, script or
  check could enforce goes to the backlog, not into prose".
- Failure signal (inferred): whatever the transcript shows; no
  exit-code logic.
- Relation: adopted in spirit: the playbook's user-approved edit and
  "check before prose" (R25, R28); no new capture.

**claude-reflect** — BayramAnnakov/claude-reflect at `b6c4232`
(2026-10-03), plugin 3.3.1.

- Captures (verified, `hooks/hooks.json`, README): a UserPromptSubmit
  hook (`capture_learning.py`) regex-matches corrections ("no, use X",
  "actually…"), praise and `remember:`; a model check at `/reflect` adds
  other languages; confidence 0.60–0.95.
- Also (verified): a PreCompact backup, a SessionStart reminder, a
  post-commit reminder, and `extract_tool_errors.py`, a post-hoc scan of
  transcripts for repeated errors (default min count 2).
- Where (verified, `reflect_utils.py`):
  `~/.claude/projects/<encoded>/learnings-queue.json`.
- Promotion (verified): `/reflect` human review → a bullet in
  `CLAUDE.md` (global or project).
- Failure signal (verified): tool results with `is_error == true` in the
  transcript; no exit-code parsing.
- Relation: correction phrase-match on UserPromptSubmit adopted (L1, our
  own phrases); queue outside the repo rejected (P7).

**Every compound-engineering** — EveryInc/compound-engineering-plugin at
`0f34f50` (2026-12-21), plugin 3.41.0; `docs/guides/ce-compound.md`.

- Captures (verified): `/ce-compound` after a verified fix that
  "corrected a wrong belief"; agent-written, interactive or
  `mode:non-interactive` from a standing instruction; no hook.
- Where (verified): the cheapest form that stops the repeat: a test or
  lint rule (proved to pass, and to fail on the defect), else
  `CODING_STANDARDS.md`, else a learning in `docs/solutions/<category>/`.
- Promotion (verified): "a lesson that came back" (overlap High with an
  existing learning) forces a stronger form and trims the note;
  `ce-plan` reads `docs/solutions/` back.
- Failure signal (inferred): none; triggered by a solved problem.
- Relation: check-before-prose matches R28 (adopted earlier); reading
  lessons back during `cap:plan` → backlog (no lines yet); "a lesson
  that came back forces a stronger form" → candidate for
  `playbooks/harness-improvement.md`.

**Cline Memory Bank** — docs.cline.bot/prompting/cline-memory-bank (no
page date).

- Captures (verified): six Markdown files in `memory-bank/`; the agent
  updates them on "update memory bank", after significant changes or new
  patterns.
- When (verified): instruction-driven; no hook, no tool-output capture,
  no failure detection described.
- Relation: none adopted; same "state in the repo" choice as P7
  (inferred), but no signal capture.

**Google SRE book, "Postmortem Culture: Learning from Failure"** (Lunney,
Lueder; sre.google/sre-book/postmortem-culture).

- Captures (verified): a postmortem written after defined triggers
  (downtime, data loss, on-call action, slow resolution, a monitoring
  miss), blameless, from a template; reviewed, then kept in a team or
  organization repository.
- Promotion (verified): agreed follow-up actions; reviewers ask whether
  "resulting bug fixes [are] at appropriate priority". The chapter names
  no tracking system (inferred: a bug tracker).
- Failure signal (verified): triggers set before an incident, not read
  from tool output.
- Relation: a status per friction line tracked to its fix → backlog
  (the file is append-only); triggers fixed in advance match the listed
  signals in `templates/friction.md` (inferred).

**OpenAI, "Harness engineering"** (Lopopolo, 2026-02-11;
openai.com/index/harness-engineering).

- Captures (verified): "When the agent struggles, we treat it as a
  signal"; review comments and bugs become doc updates "or encoded
  directly into tooling"; "we promote the rule into code".
- Where (verified): `AGENTS.md` as a ~100-line map; `docs/` as the
  system of record; plans and tech debt versioned in the repo;
  lint messages carry the fix.
- Failure signal (verified): no exit-code or tool-output parsing
  described; logs, metrics, traces for the app.
- Relation: matches P11 and R28 (adopted before v0.4.2); no new item.

**Reflexion** — Shinn et al., arXiv 2303.11366 v4 (2023-10-10).

- Captures (verified): after each failed trial a self-reflection model
  writes verbal feedback, appended to an episodic memory bounded to
  Ω = 1–3 entries.
- Failure signal (verified): an evaluator's score (binary or scalar);
  for code, self-generated unit tests that fail; ALFWorld uses a
  heuristic (same action 3 times, or more than 30 actions).
- Relation: within one task only, nothing persists across sessions
  (inferred); none adopted. It supports L1's choice of an objective
  signal (a failing done command) over judgment.

Across the eight (inferred): none reads a hidden exit status. A done
command piped through `| tail` or followed by `; echo exit=$?` reaches
the host as a success (measured in the v0.4.2 T011 rerun); L1's output
markers on `PostToolUse` (commit dd07489) are this repo's own answer.

## 4.6 Eval harnesses for v0.5

Read 2026-12-21 for T002 of `docs/plans/completed/v0.5-evals.md`.
`verified` = read in the source at the version, commit or date named;
`inferred` = reasoned from it, not run. Only `--help` and one T003 probe
were run here; nothing was installed.

**`claude plugin eval`**: Claude Code 2.1.351; docs page
code.claude.com/docs/en/plugin-evals (no page date).

- Runs (verified): one isolated `claude -p` child per run, with a temp
  home, workspace and config, and only the plugin under test loaded.
  Project `.claude/` and `CLAUDE.md` do not load, even when a scaffold
  writes them. Bash runs under Claude Code's OS sandbox; "native Windows
  has no backend", so shell suites need WSL2. Measured in T003
  (2026-12-21): a case granting Bash was refused on this Windows machine
  ("sandbox required but unavailable"), both arms, cost 0.
- Setup (verified): `context.scaffold_script` writes files or git state,
  only with `--scaffold`; minimal environment, 120 s limit, git hooks
  off.
- Graders (verified): `regex`, `tool_used`, `tool_order`, `file_exists`,
  `llm`, `baseline`, over the last message, the trace, created paths or
  one file's contents. None runs a command after the run; `file_exists`
  misses edited or scaffolded files.
- Baseline (verified): `--ablation with-without` (default) reports
  `WITH`, `W/OUT` and `Δ`. Repeats: `runs` 1–50, default 3; the case
  score is the mean, no range field named.
- Usage (verified): suite `costUsd` and `durationSeconds`; per run
  `turns` and `costUsd` (seen in the T003 JSON); no token field.
- Cost (verified): `--max-cost-usd`, exit 2 with partial results. The
  report is published to claude.ai unless `--no-publish`.
- License (verified): proprietary, Anthropic Commercial Terms.
- Fit for v0.5: no command rerun, no bare-remote refs, no tokens, and no
  shell on native Windows; not the runner here (inferred).

**Inspect AI**: UKGovernmentBEIS/inspect_ai 0.3.298 (2026-12-16), MIT;
docs inspect.aisi.org.uk.

- Runs (verified): sandboxes `docker`, `k8s`, cloud and VM plugins, or
  `local`; scorers call `sandbox().exec(...)` and `read_file()`, so a
  grader can run `git` or the done command in the final tree.
- Repeats (verified): epochs with `mean`, `median`, `pass_at_{k}`
  reducers; `var()`, `std()`, `stderr()`, `bootstrap_stderr()`.
- Limits (verified): `message_limit`, `token_limit`, `cost_limit`,
  `time_limit` per sample.
- Agent (verified, meridianlabs-ai/inspect_swe 0.3.6, MIT): a
  `claude_code()` agent in the sandbox takes `skills`; plugins or a
  plugin dir are not mentioned.
- Fit for v0.5: the best grader model, but Docker plus Python deps, and
  loading a whole plugin with hooks is not documented (inferred).

**promptfoo**: promptfoo/promptfoo 0.128.0 (2026-12-13), MIT.

- Runs (verified): provider `anthropic:claude-agent-sdk` with
  `working_dir`, `copy_working_dir`, `plugins`, `setting_sources`,
  `max_turns`, `max_budget_usd`; output `tokenUsage`, `cost`,
  `metadata.toolCalls`, `metadata.skillCalls`; `--repeat <n>`.
- Fit for v0.5: close, but Node and the Agent SDK rather than the
  `claude` CLI; repo-state checks would be our own JS (inferred).

**context-mode `bench/`**: mksglu/context-mode at `5efa794`
(2026-12-21), Elastic License 2.0; `bench/RESULTS.md`,
`bench/live/README.md`.

- Runs (verified): Node scripts call `claude -p --output-format
  stream-json --setting-sources project --max-budget-usd 0.25`, one
  fresh temp git repo per session; the "on" arm adds `--plugin-dir`.
- Grading (verified): `check(finalText, repoDir)` per task; tokens and
  `total_cost_usd` from the stream-json `result` event, labelled "a
  list-price estimate". 3 runs per task and arm, interleaved, median,
  min and max, "direction only"; raw rows outside the repo.
- Fit for v0.5: the same shape as the chosen runner; method copied, code
  not (ELv2, Node).

Decision (T003, auto): our own runner — `claude -p` with stream-json in
throwaway repos, graded by `scripts/evals.py` — is the only option that
reruns the done command, reads bare-remote refs and records tokens and
turns per run, with no Docker or WSL2.

## 4.7 Model and effort per kind of work

Read 2026-12-22 after the user saw every subagent run on the main
session's model. Labels as in 4.6; `searched` = seen only in search
results or a mirror, not in the source. Nothing was installed or run.

**Claude Code** (docs code.claude.com/docs/en/sub-agents and
model-config, read 2026-12-22, no page date):

- Subagent model (verified): `sonnet`, `opus`, `haiku`, `fable`, a full
  model ID, or `inherit`. Order: the Agent call's `model` parameter
  (alias only), then the agent file's `model`, then
  `CLAUDE_CODE_SUBAGENT_MODEL`, then the parent's model. Omitted
  everywhere, a subagent runs on the parent's model.
- Built-in Explore and Plan run on the parent's model;
  `CLAUDE_CODE_SUBAGENT_MODEL` alone does not move them (verified). A
  project agent named `Explore` replaces the built-in and keeps its own
  `model`, e.g. `haiku` (verified).
- Effort (verified): `low`, `medium`, `high`, `xhigh`, `max`, by model;
  an agent file's `effort` field and a per-call `effort` parameter;
  `CLAUDE_CODE_EFFORT_LEVEL` wins over both. Per-level advice and the
  `medium` default for Opus 5.5 come from a summary of the page, not the
  raw text (inferred): `low` for a rename or a first sketch, `medium`
  for scoped daily work, `high` for a bug in existing code, `max`
  "prone to overthinking".
- Aliases (verified): `opus` "the recommended starting point for most
  coding"; `sonnet` "lighter, well-scoped tasks"; `haiku` "simple
  tasks"; `fable` "hardest and longest-running tasks"; `opusplan` plans
  on Opus and executes on Sonnet.
- Anthropic blog "Choosing a Claude model and effort level in Claude
  Code" (2026-07-07, verified): smaller models for routine work, larger
  for "subtle bugs, unfamiliar domains, or architecture decisions";
  "for most tasks you should use the model's default effort level";
  diagnose "did it not try hard enough, or did it not know enough?"
  (effort vs model). Its "roughly 7x more tokens" at high effort is one
  illustration, not a benchmark. No per-role or subagent table.

**pstack** 0.9.188 (`models.json`, `skills/poteto-mode/SKILL.md`, read
from the local plugin cache, verified):

- Tiers, not names: `default` opus, `worker` sonnet, `strongest` fable,
  `panel` of four; roles map to tiers (feature and refactor `worker`;
  bug, perf, judgment `default`); a per-user sheet overrides a role,
  `inherit-parent` omits the model.
- Effort: start from the role's level; one step up for the hardest work,
  one down for judgment, two or more down for routine work; nothing
  above `xhigh` unless the sheet says so. `strongest` only when the user
  names it or two `xhigh` runs on the role's model failed their check.

**ECC** 2.2.3 (agent frontmatter, `rules/common/performance.md`, local
cache, verified): of 72 agents, 6 `haiku` (docs-lookup, doc-updater,
comment-analyzer, conversation-analyzer, opensource-forker,
opensource-packager), 62 `sonnet`
(builders, reviewers, resolvers), 4 `opus` (architect, planner,
spec-miner, healthcare-reviewer). Its README suggests
`CLAUDE_CODE_SUBAGENT_MODEL=haiku` and effort `medium`; the rule text
calls Haiku "90% of Sonnet capability" with no source (inferred: a
claim, not a measurement).

**GSD** (gsd-build/get-shit-done, `references/model-profiles.md` on
`main`, read 2026-12-22, verified): profiles `quality`, `balanced`
(default), `budget`, plus `inherit` for other providers. Balanced:
planner opus; executor, debugger, researchers, verifiers sonnet;
codebase mapper haiku. Budget moves research and verification to
haiku. Its reason for keeping verifiers off haiku in balanced: "Haiku
may miss subtle gaps". The `inherit` note conflicts with its own table.

**Others** (searched): Aider's weak model (commit messages, history
summaries) and architect/editor pair; claude-code-router routes
`background`, `think`, `longContext` to different models;
oh-my-opencode gives each agent (Explore, Librarian, Oracle) its own
model and a fallback chain.

Common ground (inferred from the above): roles map to abstract tiers
and one file maps tiers to models; the cheapest tier does read-only
work only; review and verification stay at least at the middle tier;
the top tier is reached on a failure signal, not on a feeling of
difficulty. None of these projects publishes a measured quality loss
for the cheaper tier, so for tientien-mode it is experiment X3 in
`docs/plans/completed/improvement-roadmap.md`, not a rule yet.

## 4.8 Size tiers and optional artifacts (size tier v2)

Read 2026-12-19 for `docs/plans/active/size-tier-v2.md` (approved
2026-12-22). Labels: `read` = read in that session, which kept no
verified/unverified mark per source; not re-read on 2026-12-22, so
treat each line as `inferred` until re-read. Nothing was installed or
run.

- **BMAD v7 docs** (read 2026-12-19): "scope and coupling" pick the
  planning track, "stakes" decide planning depth and sign-off; start at
  the lowest track, move up only when the work grows. Same split as Z1:
  size by scope, risk by stakes.
- **OpenSpec** `schemas/spec-driven/schema.yaml` on main (read
  2026-12-19): `design.md` "create only if any apply" (cross-cutting
  change, new external dependency, data model change, security,
  performance or migration complexity, ambiguity); `skip_specs: true`
  when no behavior changes. Model for Z2 (an artifact per signal).
- **GSD** `commands/gsd/quick.md` (read 2026-12-19): optional steps
  added by flags (`--discuss --research --validate` = `--full`); `fast`
  runs with "no subagents, no planning overhead". Model for Z2 and Z5.
- **spec-kit** issue #1174 (closed; delivered as the community TinySpec
  extension, PR #2147; read 2026-12-19): a one-button change gave 30
  files for under 20 lines; TinySpec answers with one file under 80
  lines. Evidence for Z3.
- **Rust RFC 2904** (read 2026-12-19): size is "not necessarily related to the
  number of lines".
- Not adopted: a "trivial" tier below small (GSD `fast`, BMAD Trivial)
  and an LLM complexity score (Task Master 1–10); reasons in the plan's
  Decisions.

## 4.9 Independent review in solo (modes-v2 M1)

Read 2026-12-22 for `docs/plans/completed/modes-v2.md` Q3. Through web
search summaries and one fetched abstract and HTML page; the skill and
agent files themselves were not opened at a pinned commit, so each line
is `inferred` until re-read there.

- **Superpowers** `subagent-driven-development` (search summaries of
  `obra/superpowers`): every task gets a fresh implementer, then a spec
  compliance reviewer, then a code quality reviewer, each with a
  fix-and-re-review loop, and a final whole-branch review. Review on
  every task whatever the stakes: the costliest shape.
- **GSD** `gsd-plan-checker` and `gsd-verifier` (mintlify docs, npm
  mirrors): one check that plans will reach the goal before execution,
  one check that the phase reached its goal after it; findings carry a
  severity. No per-task review and no risk-scaled depth.
- **arXiv 2610.01471** "When Does a Second Model Help? Cross-Model
  Review in LLM Verification" (v2, 2026-10-06; one author, not peer
  reviewed; 30 artifacts, 150 seeded errors, Claude Opus 4.6 as
  generator). F1: self-review in the same session 27.1, fresh session
  same model 28.6, same-model subagent 23.8, GPT-5.4 as reviewer 32.3,
  Gemini 2.5 Flash 24.0. A fresh review plus one cross-model review
  found 56.7% of the errors against 42.7% for two fresh same-model
  reviews (Holm-adjusted p = .006). On code alone the fresh same-model
  review led (40.7 against 37.2). Reviewer independence and capability
  are confounded, as the paper says.
- Adopted for M1 (user, 2026-12-22): no same-model Reviewer subagent in
  solo; at high risk the reply suggests a second-model review the user
  starts. Not adopted: Superpowers' review per task (cost, and the
  v0.5 evals showed no review gap at medium).
- Correction at Gate 1 (user, 2026-12-22, `modes-v2.md` D4 (a)): the
  catalog's read-only review candidates (`cap:review`, `runs: all`)
  already ran in solo and keep running, labelled "same model, fresh
  context"; what is dropped is a Reviewer role added on top. The paper
  above measured generic same-model review, not these agents.

## 4.10 Modes in other agent tools (modes-v2)

Survey 2026-12-18 from each tool's public docs, moved here from
`docs/plans/completed/modes-v2.md` when it opened (2026-12-22); `inferred`
until re-read at a pinned version.

- Task modes the user picks: Aider `code`, `architect`, `ask`, `help`
  (`/ask` for one message, `/chat-mode` for the session; architect pairs
  an architect model with an editor model); Roo Code Code, Architect
  (edits `.md` only), Ask, Debug, Orchestrator, custom modes from tool
  groups, `switch_mode` needs the user's approval; Cline Plan (no edits,
  no commands) and Act, optionally on different models; Cursor Agent,
  Ask, Plan.
- Permission modes the host owns: Claude Code `default`, `acceptEdits`,
  `plan`, `auto`, `dontAsk`, `bypassPermissions`; Codex sandbox
  `read-only`, `workspace-write`, `danger-full-access` with approval
  `on-request` or `never`.
- Process scale: BMAD tracks Quick Flow, BMad Method, Enterprise, chosen
  by the user and upgradable.
- Taken: none of these as modes. tientien-mode keeps task type in
  routing (S to W), autonomy in PROCEED/PARK/HALT and the gates, scale in
  size tiers; only who checks whom is a mode. Rejected: user-picked task
  modes (a mode the user forgets to switch is a known failure in tools
  that have them) and permission modes of our own (text only, could
  disagree with the host).

## 4.11 Onboarding without a setup wall (onboarding v2)

Read 2026-12-22 with `gh api` at the commit shown, for
`docs/plans/completed/onboarding-v2.md` (Q1 (a′)). Nothing was installed
or run.

- **Aider** (`Aider-AI/aider` at `5dc9490bb35f`,
  `aider/website/docs/usage.md`): run `aider <files>` and type the
  change at the prompt; the session starts on the task, with no setup
  step (it prints the git repo and repo-map size, then waits for the
  request). Model for "a small task runs first".
- **GSD** (`gsd-build/get-shit-done` at `bdcaab2c752d`,
  `docs/CONFIGURATION.md`, `commands/gsd/new-project.md`): `mode:
  yolo` "auto-approves decisions; `interactive` confirms at each step",
  recommended for prototyping; `new-project --auto` asks the config
  questions, then "runs research → requirements → roadmap without
  further interaction". Model for one combined approval after a short
  interview.
- **Cookiecutter** (`cookiecutter/cookiecutter` at `c88fbe921c97`,
  `docs/advanced/suppressing_prompts.rst`): `no_input` suppresses the
  prompts and uses the template's defaults. Model for "skip the
  questions": build on stated defaults, list them.
- Not adopted: GSD's persistent `yolo` mode. A mode that skips every
  gate grants the agent autonomy (`core/autonomy.md`), so "skip" here
  holds for one message and never for commits, push or PR.

## 4.12 One spec per area, history archived (wave 4 subtraction)

Read 2026-12-22 with `gh api` at the commit shown, for
`docs/plans/completed/wave4-subtraction.md` (AU21, AU23). Nothing was
installed or run.

- **OpenSpec** (`Fission-AI/OpenSpec` at `4f28a56`, `docs/concepts.md`):
  `openspec/specs/<domain>/spec.md`, one file per domain ("by feature
  area", "by component" or "by bounded context"), is "the source of
  truth — how your system currently behaves". Proposed work lives apart
  in `changes/<name>/`; on archive its deltas merge into the specs and
  the change folder moves to `changes/archive/` with a date prefix, so
  the specs hold only the current behavior and the archive holds the
  why. A spec is "a behavior contract, not an implementation plan".
  Model for AU21: §6 splits by area into `docs/spec/<area>.md`, and the
  acceptance lists of shipped versions move into their completed plans
  (our archive).
- Not adopted: OpenSpec's delta-spec merge step. Here a plan edits the
  spec file directly in the same commit (R50, `docs/decisions/log.md`),
  so there is no second copy to merge.

## 4.13 Measuring a harness change (harness improvement v2)

For `docs/plans/completed/harness-improvement-v2.md` (HI1–HI8). Read
2026-12-22 unless labelled; nothing was installed or run.

- **ECC `harness-optimizer`** (verified: local plugin cache, ecc 2.2.3,
  `agents/harness-optimizer.md`): snapshot every path before a change;
  regression evals (existing hooks, tests, gates) must keep passing,
  else "automatically restore the snapshot"; capability evals run "in
  three independent trials" (pass@3), safety-critical hook regressions
  need all three (pass^3). Model for HI3 (k = 3 per arm) and HI4 (revert
  on a red regression; our snapshot is one commit per change, R25).
- **skill-creator** (verified: local `claude-plugins-official`
  marketplace, `plugins/skill-creator/skills/skill-creator/SKILL.md`):
  with-skill and baseline runs are spawned in the same turn; to improve
  an existing skill the baseline is a snapshot of the old version; timing
  and tokens are captured per run. Model for HI3's old-harness arm.
- **GEPA** (verified: `gepa-ai/gepa` at `a1c0d03`, README): evolves text
  parameters (prompts, configs) by reading full execution traces, with
  reflective mutation and Pareto-aware selection. Kept in the backlog
  (HI6): every harness change is the user's yes (P12, R25).
- **Retry and re-read loops** (verified: `anthropics/claude-code` issues
  #46968 "repeated file read/write retries waste 100K+ tokens", #72417
  "enters read-retry loop", #53578 "re-reads same file repeatedly", all
  closed). Our own transcripts show the same (plan Baseline refresh: 30
  repeated identical failures, 61 re-reads in 29 sessions). Model for
  HI7 and HI8.
- Not re-read, as noted 2026-12-18 (inferred): Claude Code `/insights`
  (friction grouped by type; HI5), Transluce Docent (batch, extract,
  cluster; HI2), Anthropic "Writing effective tools for agents" (calls,
  runtime, tokens, error types per task; HI1), Entelligence "Where AI
  coding agents waste tokens" (synthetic sessions; HI7), AutoForge PR
  #312 (a hook that stops stale-file retries after two failures; HI8).

## 4.14 Host coordination

2026-12-29. Measured by reading the linked revisions. No external
project was installed or run. The last column is inferred and feeds
the [host study](../plans/backlog/host-coordination.md). These are
research references, with no catalog or installation approval.

| Source and license at review | Mechanism observed | What to test here |
|---|---|---|
| [overstory](https://github.com/jayminwest/overstory/blob/ff38f3f76f084abcc34f519bcaa69580f6e53cf1/src/commands/sling.ts#L688-L840), MIT | Checks depth, active sessions, duplicate tasks and limits per parent. | H4 counts the whole tree. The archived project is a reference only. |
| [oh-my-codex](https://github.com/Yeachan-Heo/oh-my-codex/blob/c8fde41ae77622e5a939c7633fc9356c053db4a5/src/team/state/tasks.ts#L78-L145), MIT | Checks version on claim and owner, token and expiry on renewal. | H4 rejects a late result after reassignment. Avoid a tmux requirement. |
| [claude-codex-coordination](https://github.com/sun9huni/claude-codex-coordination/blob/f717630eb17245e3b6c5d4c98931257485bebc49/scripts/handoff.sh#L265-L326), MIT | Serializes handoffs with a directory lock when flock is unavailable. | H2 tries one writer first. H4 tests concurrent claims and stale locks on Git Bash. |
| [gastown](https://github.com/gastownhall/gastown/blob/c781c1204077a55db0f0a5413293d518ca69ee43/docs/concepts/polecat-lifecycle.md#L45-L68), MIT | Branch and review evidence outlive a session. | H2 preserves work and proof across interruptions without automatic push. |
| [herdr-synapse](https://github.com/vitalysim/herdr-synapse/blob/b8a5c5f27ddc4ddb23a4b6ee929ee3adc3bb9f6a/herdr_team/charter.py#L1-L18), Apache-2.0 | Separates human authority from delegated missions and records acknowledgments. | H1A rejects peer approval claims. Keep the existing permission gates. |
| [build-squad](https://github.com/sturlese/build-squad/blob/d8c78823874c99a9e127b5f1d33ad75b32288fac/plugins/build-squad/agents/build-squad-auditor.toml#L1-L8), MIT | Declares a sandbox in the agent file. [Codex documentation](https://developers.openai.com/codex/subagents/) says this field cannot override the parent. | H1A measures effective isolation. Generated files alone prove only configuration. |
| [codex-bridge](https://github.com/aproto9787/codex-bridge/blob/678b7c28dc677a01601dec00ffebd3ac3846e27d/codex-bridge.mjs#L1944-L1949), MIT | Starts a thread with full access and no approval prompts. | H1A rejects this policy even if messages pass. |
| [Agent Boundary Protocol](https://github.com/danieltty/agent-boundary-protocol/blob/5c25d1b07665e49fca4d10439b32d1e182df9452/tools/agent_boundary.py#L110-L178), MIT | Checks declared file ownership and observed changes separately. | H2B tests overlapping scopes and protects shared files before and after worker execution. |
| [GitHub Squad](https://github.com/github/squad/blob/d3800dbc5a46ad32596fa4361d67f97873bbd9e7/templates/scribe-charter.md#L8-L40), MIT | A designated writer consolidates accepted decisions from separate submissions. | H2B keeps Progress with the Lead. Use [role boundaries](https://github.com/github/squad/blob/d3800dbc5a46ad32596fa4361d67f97873bbd9e7/templates/charter.md#L12-L32) for H1B. |
| [oh-my-codex Verifier](https://github.com/Yeachan-Heo/oh-my-codex/blob/c8fde41ae77622e5a939c7633fc9356c053db4a5/prompts/verifier.md#L6-L28), MIT | Verifies claims against fresh evidence and identifies gaps. | H1B tests partial results separately from successful checks. |
| [hcom](https://github.com/aannoo/hcom/blob/6e5292718a35926dc0b5778fc65d3667d863c544/src/hooks/claude.rs#L667-L695), MIT | Attaches nested agents to the root when hook events cannot reliably identify the immediate parent. | H4 tracks assignments independently of hook inference. H5 separates delivery from authorization. |

[Claude subagents](https://code.claude.com/docs/en/sub-agents) and
[Claude agent teams](https://code.claude.com/docs/en/agent-teams) have
different nesting rules. Verify the exact host surface before routing.
A session-local concurrency limit cannot by itself bound another CLI.

## 4.15 Skill choice

2026-12-30. Papers: abstracts only. Repositories: the linked page or
README only, nothing installed or run. Host facts are from the hosts'
documentation. Feeds H0B and H0C of the
[host study](../plans/backlog/host-coordination.md).

| Source | What it reports | Use here |
|---|---|---|
| [Lost in Implicit Routing](https://arxiv.org/abs/2610.18522) | With 1,000 irrelevant skills, recall of the relevant one fell from 73.6% to 27.4%. Explicit selection kept 73.9%. | Choose in a separate step before the work. |
| [One Skill Too Many](https://arxiv.org/abs/2610.11647) | A similar skill took one in five runs from the installed one. The final reply named the skill used in 0.9% of those runs. | Record the choice and check what was opened. |
| [When Skill Libraries Help](https://arxiv.org/abs/2612.26833) | 9 of 54 settings improved task resolution significantly. | Measure the result, not only the use. |
| [Skill Following](https://arxiv.org/abs/2609.00549) | Several models did worse on the tasks where they retrieved a skill. | "None fits" is a valid answer. |
| [gstack-evals note](https://github.com/garrytan/gstack-evals/blob/main/docs/research-journal/notes/2026-11-21-skill-routing-hooks-claude-and-codex.md) | On Claude Code a hook naming the skill raised opens from 0/60 to 48/60. On Codex 52/60 opened it without the hook. | Test each host separately. |
| [paulrberg/agent-skills](https://github.com/PaulRBerg/agent-skills), MIT | One orchestration skill with a separate guide per host and worker pair. | The four routes. |
| [sub-agents-skills](https://github.com/shinpr/sub-agents-skills), MIT | One agent definition run on several backends. Needs Python. | Keep one role source. R54 rules out its runtime. |
| [What Do Additional Agents Buy?](https://arxiv.org/abs/2612.28759), [When Are Parallel Subagents Effective](https://arxiv.org/abs/2611.33893) | A tuned single agent matched or beat teams on the newest models tested. Parallel subagents added about 1 to 5 points at up to 3.8 times the cost. | One agent by default. |
| [Codex hooks](https://learn.chatgpt.com/docs/hooks), [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) | Plugin hooks, subagent start and stop hooks. `ask` is not supported before a tool call. | H0B. |
| [Claude skills](https://code.claude.com/docs/en/skills), [Claude subagents](https://code.claude.com/docs/en/sub-agents) | Descriptions share 1% of the context window. A subagent without `Skill` in its tools cannot invoke skills. | H0C and the Claude routes. |

Index and graph, read the same day (README or abstract only):

| Source | How it saves tokens or finds the skill | Use here |
|---|---|---|
| [graph-of-skills](https://github.com/davidliuk/graph-of-skills), MIT | Search by meaning and words, then follow dependencies backwards. Removing the graph cost 5.1 points at 1,000 skills. Python and an embedding service. | Graph later, if misses are measured. |
| [SkillDAG](https://github.com/Ericbai06/SkillDAG), MIT | Typed relations: depends on, conflicts, specializes, duplicates. The agent can propose new ones. | Names for the small set of relations. |
| [skill-depot](https://github.com/Ruhal-Doshi/skill-depot), MIT | SQLite with vectors. Returns a snippet, then an outline, then the full text. | Read in steps. |
| [skill-issue](https://github.com/SahilBachu/skill-issue), Apache-2.0 | Keyword and vector search, then a small model says yes or no for each. Three at most. Its own test: 77% to 93% right at 1,000 skills, no clear gain at 100. | "None" is a normal answer. Search the body too. |
| [hussi9/skill-router](https://github.com/hussi9/skill-router), MIT | Index cached by file hash. The project's route wins. The choice follows each subagent. | Same order of priority. |
| [skills-at-scale report](https://github.com/garrytan/g-harness-evals/blob/main/docs/benchmarks/2026-11-skills-at-scale/report.md) | A resolver raised opens of the right skill by 12 to 16 points at 1,500 skills, opened unneeded ones too, and changed no task result it could measure. | Count wrong and unneeded skills as well. |
| [SkillSeek](https://arxiv.org/abs/2609.38822) | Standard search matched a model-driven search loop at almost no extra cost. | Keyword search first. |

## 4.16 Two vendors together

2026-12-31. Feeds the [contract](../plans/completed/two-hosts.md). Read: the first study
(method, results, limits), both company posts and the JetBrains post in full; abstracts or
READMEs for the rest. Nothing installed or run.

| Source | What it reports | Limit | Use here |
|---|---|---|---|
| [Cross-Model LLM Code Review](https://arxiv.org/html/2607.21656) | Claude reviewing Codex drafts: 71.6% to 89.7% solved. Codex reviewing Claude drafts: 91.4% to 82.8%. Claude alone was best | 116 contest problems, one file each, Opus 4.7 and GPT-5.5, no tests run, and the reviewer always wrote the final program | Findings only, never a rewrite. The order matters; measure with today's models |
| [JetBrains, mixing providers](https://blog.jetbrains.com/research/2026/12/multi-code-review/) | About 100 hard tasks: a cross-vendor reviewer repaired more and broke more, net zero. With bad comments filtered out, the two strongest models gained 11.1 points against 6.3 with one vendor. No difference on simpler tasks | The filter was simulated and perfect; private tasks | Prove each finding before applying it. Use it for hard work |
| [When Does a Second Model Help?](https://arxiv.org/abs/2610.01471) | 150 planted errors: a cross-vendor review was not significantly better than a fresh session of the same model; one of each found more than two of the same | One author, preprint, abstract read | Compare with a fresh session of the same vendor |
| [Review Rarely Beats the Stronger Model](https://arxiv.org/abs/2610.15897) | Review beat the stronger model alone in 9 of 96 pairings | Open models up to 72B, abstract read | Do not claim a gain without that baseline |
| [Cognition, multi-agents](https://cognition.com/blog/multi-agents-working) | Works: one writer, others add intelligence; a reviewer with a clean context; Claude and GPT as each other's adviser, by strength | Their own experience, no numbers for the pairing | The base rule, and the adviser use |
| [Cursor, scaling agents](https://cursor.com/en/blog/scaling-agents) | Equal agents with a shared file and locks failed; planners and workers scaled. An integrator role made things slower | Large greenfield projects | No locks, no agents dividing work among themselves |
| [claude-codex-pair](https://github.com/hyj28/claude-codex-pair), MIT | Claude plans and reviews, Codex builds; fixed checks; at most two rounds; only Claude commits. macOS and Linux, Python | No measurement in the README | Wave 2, and who commits |
| [rex-pair](https://github.com/holtonma/rex-pair), [check-loop](https://github.com/novacon/check-loop) | The other vendor reviews the plan before code | Search excerpt only, no measurement | Tried in wave 1 |

## 4.17 More agents at once

2026-12-31. Feeds the [contract](../plans/completed/steady-and-fast.md): is wave 4 of the two
hosts work worth building? Read: "Solo or Spawn" and the benchmark post in full; of the
other papers the abstract, the introduction and, for the first, the conclusion.
Preprints. Nothing installed.

| Source | What it reports | Limit | Use here |
|---|---|---|---|
| [When Are Parallel Subagents Effective for Coding?](https://arxiv.org/abs/2611.33893) | Whole programs: 1 to 5 points more hidden tests at up to 3.8 times the cost, more on hard tasks. Fresh sessions progress faster early on. The gain shrinks with newer models | Mostly Codex; the part on Claude Code has one run per cell | Large work: fresh sessions through files first |
| [What Do Additional Agents Buy?](https://arxiv.org/abs/2612.28759) | With the newest models a tuned single agent matched or beat every group, usually cheaper and quicker | Few coding tasks | No sub-leads |
| [Solo or Spawn](https://arxiv.org/abs/2612.41716) | A fixed split about halved the time on ten separate bugs for some systems. Asking for subagents shortened the wait clearly on one task of three | 15 repair tasks, four Python projects; time partly estimated | Split only separate work, by a plan |
| [1, 2, 4, 8 agents](https://hardnumbers.dev/articles/multi-agent-coding-1-vs-4-vs-8-parallel-agents-a-real-benchmark) | Four agents: 2.71 times faster at 3.74 times the cost on separate files. Eight on coupled files: slower than one | One author, an older model, raw data gone, two cells that cannot be right | A tendency only |
| [How Does Communication Fail](https://arxiv.org/abs/2612.43804) | 845 team runs: messages not delivered are the most common failure; failures cost more than they harm, 87 % repairable in coding | Teams without a leader | No messages |
| [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams) | Built in, experimental, off by default, no nested teams. For same-file or dependent work the docs prefer one session or subagents | The host's own docs | Nothing to build here |
| [Codex issue 31376](https://github.com/openai/codex/issues/31376) | A dead connection is not noticed; users add a watchdog outside | Search excerpt | D55 |

## 4.18 One agent against three, measured here

2026-12-31, `evals/split/run.py`, rows in `evals/results/2026-12-31-split/runs.jsonl`. Claude
Code 2.1.358 with claude-opus-5-6, Codex 0.180.0 with gpt-6.3-astra, effort medium, native
Windows. The tasks, the hidden tests and the rule for reading the result were fixed before the
first run. A pair ran at the same time from the same start. Time is the wall clock until the
agent ended; the hidden tests ran once on what it left.

| Task | Host | One agent | Lead and three subagents | Time | Cost |
|---|---|---|---|---|---|
| Six repairs, six modules, run 1 | Claude Code | 94 s, USD 0.43 | 96 s, USD 1.12 | +2 % | 2.6 times |
| The same, run 2 | Claude Code | 100 s, USD 0.45 | 93 s, USD 0.93 | -7 % | 2.1 times |
| One change through six files, run 1 | Claude Code | 71 s, USD 0.34 | 122 s, USD 1.05 | +72 % | 3.1 times |
| The same, run 2 | Claude Code | 76 s, USD 0.57 | 128 s, USD 1.07 | +68 % | 1.9 times |
| Six repairs, run 1 | Codex | 127 s, 220 k tokens in, 4 k out | 118 s, 1,119 k in, 9 k out | -7 % | 5.1 times in (mostly cached), 2.1 times out |
| The same, run 2 | Codex | broke off, out of credits | broke off, out of credits | - | - |

Hidden tests failed in finished runs: none, of 24 and 10. Files changed again by the Lead after
the merge: two and four in run 1 of the two tasks on Claude Code, none elsewhere.

Rule fixed before: split when it takes at least 30 % less time with no more defects in both
runs. No pair comes near it. Strictly, the Claude pairs decide nothing, since the log does not
name the effort (one flag for the whole session), and Codex has one pair. Either way the default
stands, one agent, and the numbers are a tendency.

What limits it:

- Jobs of one to two minutes. The subagents started 13 to 63 s after the start, once the Lead had read
  and prepared, and after the last one ended it merged and repaired for 15 to 23 s. Nothing here
  speaks about work of an hour.
- Every finished run was free of defects, so the tasks show no difference in quality. Two
  promises of the coupled task have no test (entry and tax converted together; no `int`
  between the modules), and one test asks `subtract` to join touching spans, which its issue
  does not say. No run failed on it. Repair both before a rerun.
- Six runs went at once in each of two batches, not in alternating order as planned. A pair shared
  the load, but the times may include it.
- The cost ratios depend on the prompt cache: the two single runs of the coupled task cost
  USD 0.34 and 0.57 for about the same output.
- Reviewed by another Claude model, not by Codex, which was out of credits.

## 4.19 Reports for the person who owns the code

Read 2026-12-31, nothing installed or run. For
[own-skills](../plans/completed/own-skills.md#prior-art-read-2026-12-31-nothing-installed-or-run), whose table
holds the sources: showboat, explain-diff, the walkthrough of Antigravity. Adopted: code
copied by a command and compared by a script, the problem told on an example before the
code, links to lines, empty parts left out. Not adopted: running every block of a report
again (slow ones too, and a new dependency), HTML, video.

Measured here: report 001 named four lines of `tt_check.sh`, and a day later all four held other
code; the five reports had no link to a line; the one "try it" command of report 005 took 192 s.
Codex 0.180.0 takes a list of folders for `skills` in a plugin manifest (seen with
`codex debug prompt-input` in a temporary `CODEX_HOME`).

## 4.20 Explaining to a person who was not there

Read 2026-12-31, nothing installed or run. For [clear-replies](../plans/completed/clear-replies.md), whose table
holds what was left out and why. Both packs are under the MIT license; ideas are used, not text.

- pstack 0.9.188, `teach`, `why`, `bro`, `technical-writing`: a plain definition before the case, a
  drawing built part by part, no quiz; the reason comes from commits and decisions, not from the
  code; one thought in a sentence, one name for a thing.
- mattpocock-skills 1.3.1, `writing-for-agents`: say what to do, not what to avoid; each step ends in
  something that can be checked.
- Anthropic's skill guide: trial cases before the text, a short body. OpenAI's ExecPlan: purpose first, for
  a reader who knows nothing, and a section for discoveries with evidence.

Measured here (Claude Opus 5.6, one language, three runs a side): a fresh reader answered 5 of 5
questions from every reply, with the new text and without it. So no gain is shown; replies were about 35 %
longer with `explain` and 15 % longer with the reply rule. The cases, one short question in a new session,
were too easy. The user kept both ([rows](../../evals/results/2026-12-31-replies/runs.jsonl)).

## 4.21 Eight skills, and judging what no test can

Read 2027-01-01, nothing installed or run. For [own-skills-2](../plans/completed/own-skills-2.md), whose tables hold
what was taken and left out for each skill. Ideas are used, not text.

- pstack 0.9.188 (MIT): `sharpen`, `reframe`, `create-verification-skill`, `reflect`, `recall`, `setup-pstack`.
- mattpocock-skills 1.3.1 (MIT): `grilling`, `research`, `domain-modeling`, `writing-for-agents`, `retro`.
- ECC 2.2.3 (MIT): `prompt-optimizer`, `architecture-decision-records`, `ecc-guide`, `skill-stocktake`, `skill-comply`.
- `skill-creator` of Anthropic (Apache-2.0): with and without in clean copies, a blind comparison, requests that
  must not start the skill, and a grader that also doubts its criteria.
- Opened: [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): code where possible, a
  model where needed, people to calibrate; for research work: claims supported by sources, key facts covered, sources
  worth trusting; a case where the behavior must not occur. [agentskills.io](https://agentskills.io/skill-creation/evaluating-skills):
  drop criteria that both sides always meet. [OpenAI](https://developers.openai.com/blog/eval-skills): checks on the log
  first, then a rubric; a negative control. [Hamel Husain](https://hamel.dev/blog/posts/llm-judge/): pass or fail with a
  written critique by the one person whose judgment counts, no marks from 1 to 5.
- By a summary only: [arXiv 2606.29920](https://arxiv.org/abs/2606.29920): judges still err, mostly by taking a part for
  the whole or asking for more than is written; three to five votes help.
  [arXiv 2604.06996](https://arxiv.org/abs/2604.06996): judges favour their own family even with objective criteria.
  [arXiv 2602.11988](https://arxiv.org/abs/2602.11988): `AGENTS.md` files gave no clear gain and cost about 20 % more.
  [arXiv 2602.12670](https://arxiv.org/abs/2602.12670): short skills beat complete ones; skills a model wrote for itself
  did worse than none.

## 4.22 Questioning finished work and claims

Read 2027-01-01, nothing installed or run. For [review-and-check](../plans/completed/review-and-check.md), whose table holds
what was taken and left out. Ideas are used, not text. For part 1:

- [`fact-check`](https://github.com/garrytan/gbrain/blob/770525d413092aac0a8b7946c1a707fd17667109/skills/fact-check/SKILL.md) of gbrain
  (MIT): numbers, quotes and "the only" first; own data is computed again. [`fact-check`](https://github.com/jwynia/agent-skills/blob/e02ec7e226a6e4f8419fd3b88a1d8e472d421b32/skills/general/research/verification/fact-check/SKILL.md)
  of jwynia (MIT in its header): a separate pass; memory is no source.
- pstack 0.9.188 `interrogate` (MIT): "no findings" is a valid result.
- [Google's SRE book](https://sre.google/sre-book/evolving-sre-engagement-model/) and
  [AWS Well-Architected](https://aws.amazon.com/architecture/well-architected/) (overview page): a list made for the one
  service, early; areas that get forgotten.
- [arXiv 2605.06635](https://arxiv.org/abs/2605.06635), by a summary: most links in generated reports open, yet the source
  supports the statement in only 24 to 77 % of cases.

How such work is judged, read the same day at the user's word, before any run with the new text:

- [CR-Bench v2](https://arxiv.org/abs/2611.02566v2), abstract: known defects found and usefulness of the comments are two numbers; the
  strongest systems find about a third of known defects. Seeded faults are easier than real ones.
- [Rethinking the evaluation of LLM fact-checkers](https://arxiv.org/abs/2610.30504v1), abstract: score claim by claim, at a reference time, from named
  sources; the claims that matter most are checked worst, and a total hides it.
- [What users don't say](https://arxiv.org/html/2602.20424), method read: unstated needs of four kinds, a request that looks simple, needs that can be
  found by looking; judged on the resulting state. Its own limit holds here too: the authors chose the needs.

For part 2, read 2027-01-01 (abstracts; the SRE page in part); how such work is judged:

- A plan: [arXiv 2310.08118](https://arxiv.org/abs/2310.08118): a model (GPT-4, 2023) that checks plans waves wrong ones through "notably" often, and planning got worse than with
  a sound checker. So what a plan rests on is looked up, not judged by reading. A sound plan is in the trial for the opposite fault, as for reviews above.
- An attack: [arXiv 2610.40742](https://arxiv.org/abs/2610.40742): an answer that only mentions the planted text is not one that follows it, and the way of counting changes the ranking;
  `red-team` counts a fault only when the output is wrong for the user.
- A skill: [SkillsBench v4](https://arxiv.org/abs/2602.12670): with against without, 33.9 % to 50.5 % over 87 tasks; short, focused ones do best.
  [SWE-Skills-Bench v2](https://arxiv.org/abs/2603.15401): 92 of 98 public skills had no significant effect; the few that help add steps the agent would leave out, the harmful ones
  hold it to their template against the request.
- A failure: the [SRE workbook](https://sre.google/workbook/postmortem-culture/): actions that only repair are not enough, some have to prevent; changing how people behave is less reliable
  than changing systems.
- Broken-off work and kept lessons: **nothing found** that judges them; the criteria are our own.
