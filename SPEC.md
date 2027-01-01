# tientien-mode — Specification

Status: Draft v3 (2026-12-10). Product authority for this repo: when code,
README or design notes disagree with this file, this file wins until it is
changed. History lives in git, `CHANGELOG.md` and `docs/plans/completed/`;
the current execution plan lives in `docs/plans/active/`; each term this file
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

**Developers who combine two or more agent packs or vendors**: a solo
developer or a small team (2–5 people sharing one repo profile). A beginner who does not know where to start is not the target:
no eval scenario shows a gain for one (2026-12-23, roadmap Q-A). A person who is
new to a field or a codebase is served by clear replies (R23) and by `explain`;
teaching someone to program is not the goal. Ease of use is
the first design constraint (section 3, P1).

Situations tientien-mode must handle from one entry point: S1–S21, each
with a name, what the user says and its work type (6.13). The table lives
in [`work-types.md`](skills/tientien-mode/references/work-types.md#situations),
which is the authority for it; this file keeps the ids (R47).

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
| P5 | **Autonomy with gates.** Reversible work proceeds and is logged (PROCEED); scope, authority, cost and data questions are parked (PARK); push, PR, merge and outward actions stop (HALT). | `core/autonomy.md`; `tt_hook.sh` halt-guard asks the user before push, PR create or merge, release, tag and a merge on the default branch (plugin hook in `hooks/hooks.json`, by the user's yes under R53). The guard also asks before package publishing, a comment, review or issue on a forge, other forges' commands, and any command that moves the default branch. It reads shell commands only and its list is partial: a form it does not know, or a connected tool, runs without a question. Protection of the default branch on the server is the stronger barrier. On Codex the guard refuses instead of asking (`skills/.codex-plugin/hooks.json`, R26); messages outside the session are otherwise text only |
| P6 | **Evidence-based done.** Done = the profile's done command passes, plus acceptance tests the builder did not write (team mode). Review findings count only with evidence. | `core/principles.md`, `references/agents.md` (text only) |
| P7 | **State in files, not vendor memory.** Plans, decisions and the inbox live in the repo, so any agent from any vendor can resume. | `.tientien/`, `docs/plans/` (text only) |
| P8 | **Roles, not vendors.** Builder, Test-author, Reviewer, Skeptic, Scout are contracts; the profile maps each to a vendor/model. | `roles/`, `gen_roles.sh` |
| P9 | **Grow as you go.** Start with a minimal skeleton; suggest new structure only when a trigger fires; never more than 3 suggestions per reply. | Triggers table (section 6.5) (text only) |
| P10 | **The human still understands.** Every reply can be followed by a person who did not watch the work (R23). Plans and large or authority-touching changes are explained in the chat without being asked, the changes before they ship. | `core/principles.md` (Reply), `skills/explain/SKILL.md`; `tests/test_clear_replies.py` keeps the rule in the core; following it is text only |
| P11 | **Improve from evidence.** A lesson needs a mistake that really happened twice; it becomes a test, script or hook first, prose last; the user approves every change to the harness. | `playbooks/harness-improvement.md` (text only) |
| P12 | **Never self-grant autonomy.** A change that lets the agent do more unasked is printed for the user to apply. | `core/autonomy.md` (text only) |
| P13 | **Defaults are not authority; inspection is not permission.** A default value in code or config does not settle a product choice, and a request to read or explain does not authorize edits. | `core/autonomy.md` (first rule and ask gate; text only) |
| P14 | **Label every claim.** One label set, used the same in SPEC and `core/`: `measured` (a command or tool output seen), `inferred` (reasoned from what was read), `guess`. Never promote a label silently. | `core/principles.md` (Reply); `tests/test_spec_enforced.py` keeps this set and `core/` the same |
| P15 | **Evidence has levels.** A local command, a hook, a CI file, a CI run that passed, and branch protection are separate levels; one never proves another. | `core/principles.md` (text only) |
| P16 | **Current truth only.** Docs describe the product as it is now; history lives in git and tags, so agents do not retrieve stale authority. An "Enforced by" cell names a real check or says "text only". | `tests/test_spec_enforced.py` (every file a cell names exists; a "Not yet" cell names an open defect); `scripts/doctor.py` (R40) |
| P17 | **Confirm intent before building.** Work of medium size or higher risk starts with a playback of goal, non-goals and acceptance, and waits for the user's "ok". Medium work gives it once, together with the plan (Gate 1). A milestone contract the user approved is that "ok" for the plans it lists (R30). Product, scope, UX, data and cost questions are never settled by "it can be reverted with git". | R29, R6 (text only) |
| P18 | **Plugins first; fallback is the floor.** An installed brick that serves a phase is used, with its intent and design gates kept. When a fallback runs, the reply says so and names what would serve it better. | R3, R9–R10, R33; `scripts/doctor.py` checks every capability has a fallback with `## Done check` (the floor); `scripts/tt_resolve.sh` names each dropped candidate (`tests/test_tt_resolve.py`); using an installed brick is text only |
| P19 | **One host is the base case.** Everything works with a single host; host specifics live in one adapter per host; a second model is optional and needs the profile's data consent. | R34–R35, `scripts/doctor.py` (R40), `tt_run.sh` refuses without `data_consent` |
| P20 | **Workflow is ours, domain skill is the host's.** tientien-mode orchestrates phases (clarify … finish). Domain skills (UI, database, a language) are left to the host's own skill matching and never suppressed. | R9, R31 (text only) |

## 4. Prior art

Research notes, not authority (R51): the projects tientien-mode takes
principles from, its relation to repository-harness (4.1), pstack
candidates C1–C6 (4.2) and the Spec Kit flow mapping (4.3) are in
[`docs/research/prior-art.md`](docs/research/prior-art.md).

Rule: a principle moves from "candidate" to the core only when it fixes a
problem seen in real use (quoted, with its date) or the user asks for it.

## 5. Scope

### 5.1 Hosts

| Host | Level | Meaning |
|---|---|---|
| Claude Code | **Full** | Plugin install, hooks, role agent files, adapter, tests |
| Codex CLI | **Partial** | Skill install, host adapter (`adapters/hosts/codex.md`, R34), role agent files, `tt_run.sh`, tests; session state and halt guard through the plugin, after the user trusts them; no context budget. The live checks passed 2026-12-31 (`docs/plans/completed/codex-parity.md`, `docs/plans/completed/codex-acceptance.md`). Still Partial: no context budget, and no push guard until the user trusts the hooks, again after each update |
| Cursor, Gemini CLI, others | Later | Skill copy only (Cursor today); host adapters (R34) not planned in a milestone yet |

### 5.2 Engines

| Engine | Level |
|---|---|
| None (fallbacks) | Full: every capability works with `bricks: []` |
| ECC | Mapped in `catalog/bricks.yaml` |
| Codex (as second model) | Mapped; starts only per mode rules and the profile's data consent (R35) |
| Claude (as second model) | Reviews, and builds one part without a shell, started from Codex through `tt_run.sh`; starts only per mode rules and the profile's data consent (R35) |
| Spec Kit | Mapped (v0.4, `v1.5.1`): serves the spec-driven phases ([prior art 4.4](docs/research/prior-art.md)) when its skills are in the repo; its `specs/` and constitution are used where it serves. Accepted on Claude Code (C1); implement may still run by hand |
| Superpowers | Mapped (v0.4, `22f0b46`): clarify, plan, implement, debug, verify, review; not finish (it merges or pushes itself). Accepted on Claude Code (C2, in v0.4.1, 2026-12-18) |
| Others | A catalog entry each, no code change: one entry shape for every pack, checked by `doctor.py` ([how to map a pack](docs/map-a-pack.md)) |

### 5.3 Non-goals

- Not a new engine or skill pack competing with ECC, Superpowers, Spec Kit.
  The skills beside the router serve the contract between the person and the agent
  (understand, ask, decide, verify, improve). None teaches a language or a framework.
- Not a CI replacement: gates are the project's own done command and CI.
- Never pushes, merges, tags or messages anyone without the user.
- No state in vendor memory; nothing that only one vendor can read.
- No UI, server or dashboard in v0.x.
- No performance claims ("better than X") until evals exist (section 7, v0.5).

## 6. Functional requirements

Split by area into `docs/spec/` (R51 step 4, 2026-12-22); each file is
part of this authority. Section numbers and IDs are unchanged.

| Section | Requirements | File |
|---|---|---|
| 6.1 Single entry point | R1–R5 | [`routing.md`](docs/spec/routing.md#61-single-entry-point) |
| 6.2 Autonomy | R6–R8 | [`autonomy.md`](docs/spec/autonomy.md#62-autonomy) |
| 6.3 Routing and engines | R9, R10, R11, R31, R32, R33 | [`routing.md`](docs/spec/routing.md#63-routing-and-engines) |
| 6.4 Onboarding | R12–R16 | [`onboarding.md`](docs/spec/onboarding.md#64-onboarding) |
| 6.5 Grow-as-you-go triggers | R17 | [`onboarding.md`](docs/spec/onboarding.md#65-grow-as-you-go-triggers) |
| 6.6 Modes and roles | R18–R20 | [`autonomy.md`](docs/spec/autonomy.md#66-modes-and-roles) |
| 6.7 Learning and understanding (S7, P10) | R21–R23, R60 | [`onboarding.md`](docs/spec/onboarding.md#67-learning-and-understanding-s7-p10) |
| 6.8 Self-improvement | R24, R25, R27, R28, R58 | [`harness.md`](docs/spec/harness.md#68-self-improvement) |
| 6.9 Hooks and scripts | R26, R36, R53, R54 | [`harness.md`](docs/spec/harness.md#69-hooks-and-scripts) |
| 6.10 Intent and spec-driven flow (prior art 4.3) | R29, R30, R41, R42, R43, R44, R45, R46, R50, R55, R56 | [`spec-flow.md`](docs/spec/spec-flow.md#610-intent-and-spec-driven-flow-prior-art-43) |
| 6.11 Hosts, data and lifecycle | R34, R35, R37, R38, R39, R57 | [`hosts.md`](docs/spec/hosts.md#611-hosts-data-and-lifecycle) |
| 6.12 Checks that keep the harness honest | R40 | [`harness.md`](docs/spec/harness.md#612-checks-that-keep-the-harness-honest) |
| 6.13 Work types and evidence contracts | R47–R49, R59, R61, R62 | [`work-types.md`](docs/spec/work-types.md#613-work-types-and-evidence-contracts) |
| 6.14 Context budget for specs | R51–R52 | [`spec-flow.md`](docs/spec/spec-flow.md#614-context-budget-for-specs) |

## 7. Milestones

Rule (user decision 2026-12-19, replacing "build features first" of
2026-12-10): **measure before adding rules**. A small eval with and
without tientien-mode runs before further features; its results decide
which planned items still earn their place
([`improvement-roadmap.md`](docs/plans/completed/improvement-roadmap.md)).
Each feature still needs its own done check (tests pass,
`scripts/check.sh` green).

| Version | Content | Status |
|---|---|---|
| v0.1 | Router, autonomy, roles, solo/team, catalog + doctor, init, hooks, Claude Code plugin, Codex/Cursor install, CI | Done (2026-12-02) |
| v0.1.1 | Fixes from the 2026-12-10 review (section 10): R35 consent out of portable files, R36 hooks in POSIX `sh`, per-hook switch and budget limit, R53 hook path, R8 default branch, one commit rule, R18 solo second-model, R19 merge rule, P13–P15 written into `core/`, "Enforced by" made true, first R40 checks; R51 steps 1–3 (split this SPEC) | Done (2026-12-16) |
| v0.2 | Onboarding and intent: R2 situation detection, R5 one-line setup, R29 intent interview, R30 size tier, R12 start-from-idea writing `SPEC.md` (R41 project part), R13 adopt-repo, R14 what-next, R15 scaffold payload (manifest, markers, python-uv, node), R16 dry run, R52 split and read rules for the project `SPEC.md` it writes; first R54 (no runtime for user-run scripts) | Done on Claude Code (2026-12-16); on Codex 2026-12-31 ([`codex-acceptance.md`](docs/plans/completed/codex-acceptance.md)) |
| v0.3 | Spec-driven flow and routing: R9–R10 phase capabilities with chains, `when` and per-host candidates; R41–R46 (spec, plan, tasks, analyze, implement, verify); R50 roadmap and plan template; R33 fallback files; R31 plugin discovery; R34 host adapter split (Claude Code, Codex); R47–R48 work types and evidence contracts, situations S15–S21 | Done on Claude Code (2026-12-16); on Codex 2026-12-31, B2 not applicable (`codex-acceptance.md`) |
| v0.4 | Engines as data: one catalog shape for every pack, proved with Spec Kit and Superpowers; R32 plugin recommendation from the same entries; R55 glossary; S13/S14 (R38–R39); R37 lifecycle; learning: R23 explain level, teach-back, R17 triggers, inbox review, R27–R28 | Done on Claude Code (2026-12-17); C2 not accepted (Superpowers mapped, not accepted); Codex runs open |
| v0.4.1 | Superpowers start: find why its skills were not started in the C2 runs (its SessionStart text, the router, or headless mode), fix what is ours, rerun C2 ([`v0.4.1-superpowers-start.md`](docs/plans/completed/v0.4.1-superpowers-start.md)) | Done on Claude Code (2026-12-18): C2 passes, CI green |
| v0.4.2 | Friction capture: HALT guard hook (AU1), a project hook that records a failing done command and flags corrections, repeated rules at session start, hook robustness (AU5) ([`v0.4.2-friction-capture.md`](docs/plans/completed/v0.4.2-friction-capture.md), [`halt-guard.md`](docs/plans/completed/halt-guard.md)) | Done on Claude Code (2026-12-21): PR #7 and #8, fresh-session rerun passed, CI green |
| v0.5 | `evals/`: scenarios drawn from the R49 coverage matrix, baseline without tientien-mode, pass rate, tokens, human interventions | Done on Claude Code (2026-12-22): first slice, 7.5 V1–V4 met, PR #9, CI green ([`v0.5-evals.md`](docs/plans/completed/v0.5-evals.md) Result); later arms in the roadmap's wave 5 |
| v0.6 | Less ceremony: size tier by scope (R30), artifacts by signal (R41), lean plan file (R50), size and risk gate the bricks, first reply by size (R3) ([`size-tier-v2.md`](docs/plans/completed/size-tier-v2.md)) | Done on Claude Code (2026-12-22): PR #12, eval rerun EV0 and EV3 at score 1.00; D18 fixed after it (`evals/ev6`, 2 of 2) |

Acceptance lists of shipped versions live in the `## Acceptance` section
of each version's completed plan; ids never change: A for
[v0.2](docs/plans/completed/v0.2-onboarding.md), B for
[v0.3](docs/plans/completed/v0.3-spec-flow.md), C for
[v0.4](docs/plans/completed/v0.4-engines-learning.md), F for
[v0.4.2](docs/plans/completed/v0.4.2-friction-capture.md), V for
[v0.5](docs/plans/completed/v0.5-evals.md).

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
- OpenSpec, BMAD principles in section 4 are from memory; read their
  sources before adopting more from them. (Spec Kit was read 2026-12-10;
  its `clarify` and `converge` steps were read only in part.)
- R30 thresholds (3 and 10 files): in use since 2026-12-16 (user); revisit
  after real use.

## 10. Known defects

Execution state, not product truth (P16, R51): open defects from the
2026-12-10 review and later, with what fixes each, are tracked in
[`docs/plans/active/known-defects.md`](docs/plans/active/known-defects.md)
(D1–D8 and D13 fixed in v0.1.1,
[`docs/plans/completed/v0.1.1-fixes.md`](docs/plans/completed/v0.1.1-fixes.md)).
IDs never change; a fixed defect is removed from that list.
