# Agents and subagents

Which agent does what. The Lead (main thread) orchestrates and writes
code: it holds the plan, talks to the user, passes gates, commits and
merges results. It does not bulk-read files. A second vendor's model gives
the cross-provider opinion (Second model, below). Roles are provisional
until the experiments below are measured.

## Roles (team mode)

The profile's `roles` maps each role to a runtime; a role it leaves out
runs as `lead`. In solo mode the main
thread plays every role except Scout; read-only review candidates the
catalog resolves still run, and the report labels them "same model, fresh
context" (SPEC R18).

| Role | Job | Permissions | Returns |
|---|---|---|---|
| Lead (main thread) | holds plan, talks to the user, gates, commits | all; no bulk reading | - |
| Scout | read, trace flows | read-only | summary with `file:line` |
| Architect | decompose, design, name forks | read-only | plan draft |
| Test-author | acceptance tests from the authority files, without reading the implementation | test files only | failing tests the Builder may not edit |
| Builder | implement one task card | own files or worktree | diff + done-command evidence |
| Verifier | reproduce, run checks | run, no edits | evidence |
| Reviewer | independent review in a fresh context | read-only | findings with evidence |
| Skeptic | adversarial review of a high-risk branch or design | run, no edits | findings with evidence |
| Explainer | walkthrough for the user | read-only | an explanation as `../explain/SKILL.md` asks |
| Quality gate (harness) | done command, acceptance tests, `tt_guard` | run, no edits | pass or fail |
| Human (user) | authority, scope, cost, merges | - | decisions |

The checker differs from the maker: Test-author, Reviewer and Skeptic run
on a different model (or vendor) than the Builder, whichever vendor
builds; the profile's `roles` picks them, never a fixed split. Done is
decided by the quality gate: the done command plus the Test-author's
acceptance tests, protected from the Builder by `tt_guard --protect`.

## Three levels of checking

| Level | Who | Context | Counts as independent? |
|---|---|---|---|
| Self-review | Builder, before handing back | same as the build | no |
| Independent review | Reviewer, Skeptic | fresh, findings only | yes, as claims needing evidence |
| Acceptance verification | quality gate | none: tools only | yes: pass or fail |

## Risk tiers

Name the tier in the first message of a task; it decides which roles run.
The highest matching row wins.

| Tier | Signals | Roles |
|---|---|---|
| Low | docs, config, renames, one file already covered by tests | Builder self-review + quality gate |
| Medium | new logic, several files, untested code | + one independent review |
| High | numbers that get reported (metrics, gold data, splits), security or secrets, data loss, authority-governed behavior | + Test-author first, + cross-model review |

In solo (SPEC R18) no Reviewer or Skeptic role runs; the only
fresh-context check is a read-only review candidate the catalog resolves
(same model). Medium with none ends at Builder self-review and the quality
gate; the report says `no independent review (solo)`. High: the main thread writes the acceptance tests before the
code, and the reply suggests, in one line, a second-model review the user
starts (`Second model` below).

## Size tiers

Name the size tier beside the risk tier in the first message (SPEC R30).
Size reads scope only; authority files and security-sensitive areas are
risk signals (Risk tiers, above) and open Gate 1, not size signals.
Count the files the change will touch; recount after planning. The first
matching row wins. A milestone's `Size` in the project `SPEC.md` is the
starting tier: raise it only for a large signal you name, never lower it.

| Tier | Signals | Artifacts and gate |
|---|---|---|
| Large | ≥ 10 files, a breaking change to a public interface or schema (removed, renamed or changed in meaning; data needing a migration), or a new user-facing dependency. An addition that keeps old callers and data working is not breaking | a plan file plus a spec folder in the profile's `specs` (`spec.md`, `tasks.md`); analyze before implement; Gate 1 (plan approval) |
| Small | ≤ 3 files, and none of the large signals | the task, its acceptance and the done command; no plan file |
| Medium | everything else | one plan file in the profile's `plans` folder, spec and tasks inside it; Gate 1, once |

The profile's `size_tiers` (`{small: 3, large: 10}`) overrides the counts.

These are the fallbacks' artifacts. When a brick's skill serves clarify,
specify or plan, it is started and its own artifacts (its design doc, its
plan) stand in for those sections; the plan file links them. An answer
to a parked question is not that skill's clarify.

Size and risk decide which resolved candidates start: small size with
low risk runs the fallbacks unless the user names a brick; a `runs: all`
phase starts every match for high risk, the first match for medium,
none for low (its fallback runs).

## Evidence

A finding is accepted when it carries one of: a test or reproducible
input with its wrong output; the authority or contract sentence it
breaks plus the code path (`file:line`); a static-analysis result; a data
flow from untrusted input to a sink; a measured number with its baseline.
Otherwise it is "not verified" and nothing changes. A fix for an accepted
behavior defect lands with a regression test (from the Test-author when
the tier is high).

## Stopping a review loop

- Done when the quality gate passes and no accepted high or medium
  finding is open.
- At most two review-fix rounds; a round with no new verified high or
  medium finding ends the loop early.
- A re-review covers only the fix diff. A dismissed finding reopens only
  with new evidence.
- Triage: defect with evidence → fix; contract or authority question →
  the user; preference with no repository rule → note it, change nothing.
- A fix that turns a passing acceptance test red is reverted.
- Still disputed after two rounds → report both positions to the user
  and stop.

Scout, Test-author, Builder, Reviewer and Skeptic have files in `roles/`
(vendor-free). `scripts/gen_roles.sh` turns them into subagents named
`tt-<role>`, one agent file per runtime (`adapters/hosts/claude-code.md`,
`adapters/second-model/openai.md`), with models taken from the profile's `roles`. Edit
`roles/`, then rerun the script; a test fails when the generated files are
stale. When a brick offers the role (e.g. `cap:explore` for Scout), either
may be used.

Scripts in this skill are POSIX `sh` with `git` (SPEC R54): run them as
`sh <skill folder>/scripts/<name>.sh` from the project root; on Windows
`sh` comes with Git for Windows.

Enforcing permissions (a role file is only an instruction):
- A role on a runtime without its own sandbox starts through its
  launcher (`adapters/second-model/openai.md`: `scripts/tt_run.sh`), which picks the
  sandbox from the role's level (read-only; run-only in a throwaway
  worktree; writers only in a linked worktree) and the model and effort
  from the profile.
- Every role on any vendor ends with `scripts/tt_guard.sh`: take
  `--worker snapshot` before the kickoff, run `check <role> <snapshot>` after
  (`--allow` the card's scope, `--protect` the Test-author's tests). A
  violation discards the result; the guard only reports, the Lead reverts.
  A launcher does both itself.
- Writers (Test-author, Builder) work in their own worktree
  (`git worktree add <dir> -b <branch>`). Merge rule, one for all files:
  the guard passes, the Lead reads the worker's diff, commits it in that
  worktree and merges its branch into the feature branch, and the done
  command passes there; merging into the
  default branch is always HALT (`core/autonomy.md`).
- Read-only roles (Scout, Reviewer) may run read-only commands such as
  `git diff`; the Reviewer and Skeptic review the working-tree diff,
  uncommitted changes included. The launcher gives both a throwaway copy
  without files git ignores and without `.env*`, and names what it left out.

## By phase

| Phase | Agent | Returns |
|---|---|---|
| Read many files, trace a flow | `cap:explore`, else the Scout role | Summary with `file:line`, never whole files |
| Large task or design fork | `cap:decide` | Draft the main thread copies into the plan |
| Per-step review | Reviewer role, plus `cap:review` (every candidate that matches the stack), in parallel | Findings; the main thread merges them |
| Topic review | the profile's `routes`, `cap:security-review` (input, external calls, secrets) | Findings |
| Branch review | `cap:branch-review` in the background plus `cap:review` | Merged findings: act / consider / dismiss; the merger never edits |
| Stuck after two failed fixes | `cap:rescue`, diagnosis only | Root-cause hypothesis |
| Two viable designs | Arena: main thread builds A, `cap:arena-build` builds B in its own worktree | Both measured against one rubric, then pick |
| Library docs, web pages | `cap:docs-lookup`, a web-fetch agent | Short answer with sources |

## Rules

- At most 3-5 agents at once; the user is the only reviewer.
- Nesting at most 2 levels: Lead may start a sub-lead, which may start
  specialists. One Reviewer per 3-4 Builders. An agent stuck for 3 rounds
  is stopped and its task reassigned.
- One file, one writer. Parallel writers each get their own worktree
  (how: the host's adapter in `adapters/hosts/`).
- "Make it fast": still one agent for work that one agent ends in about two minutes. Say
  why in one line. This is the default, not a proof: measured 2026-12-31 on one host, two
  runs a cell, three subagents under a Lead took as long as one agent on six separate
  repairs (-7 to +2 %) and about 70 % longer on one change through six files, at 1.9 to 3.1
  times the cost. No finished run failed a hidden test. Longer work was not measured: there
  the gain is a guess, so name the separate parts and the extra cost, and let the user
  choose. In `solo` no subagent writes (SPEC R18): suggest `team`.
- Every kickoff follows the `worker.md` rule in `core/principles.md`: goal, scope
  (file paths), success check. Ask for a summary, not raw output.
- Cheaper models suit exploration and review; keep the main thread on
  the strongest model.
- A second model runs in the background while the Lead keeps working
  (`adapters/second-model/`).
- Skip delegation for small edits: a subagent starts cold and re-reads.

## Second model

A second vendor's model (catalog bricks with `second_model`; specifics in
the vendor's adapter in `adapters/second-model/`) is used where an
independent model pays off, never as a blocker; in solo mode only when the
user starts it.

- Not for low-risk tasks, docs, or answering questions.
- Three uses that only read, through the vendor's launcher:

  | Use | When | Card asks for |
  |---|---|---|
  | Question the plan | large or high risk, before the user's Gate 1 | gaps and wrong assumptions, each with the file or rule it rests on |
  | Review the change | high risk, beside the review on the host | findings with evidence, never a patch |
  | Diagnose | after two failed fixes, when the user says yes | a cause, and how to prove it |

  Elsewhere a fresh context on the host is the default, and the other vendor
  runs when the user asks. Measured 2026-12-31: on two small changes with
  seeded defects both found all of them; on one large real change each found
  about seven defects the other missed. So it adds to a hard review and
  replaces none.
- A finding changes nothing until the Lead has proved it: a failing test, or
  the broken rule with its code path. Apply one, rerun the check, then the
  next. What cannot be proved is listed for the user.
- A part for the other vendor's Builder: only when it is separable, with files of its
  own. In this order: the Lead writes the card and a check that fails, in a test file
  of its own; copies that file into the worktree, not committed; starts the launcher
  with `--base <commit of the card>`, `--allow` per file and `--protect` for the test; reads the diff before it runs
  anything, since the check runs with the Lead's rights; runs the check there itself;
  commits part and test together and merges. One outside writer at a time (the launcher
  refuses a second). A run that touched what it may not: remove the worktree and make a
  new one. Before a second round clear what the check left there (caches). `blocked` or an unchanged folder is exit 3, never a part. A
  failed check goes back once with its output, then the Lead builds it.
- One writer per working tree: the Lead edits the feature branch; every
  other writer (Builder or Test-author, either vendor) works in its own
  worktree (a sibling folder) on its own branch.
- Handoff, on every host: the card names the process skill (plan, test,
  review, verify) that fits the role, the phase and the host the worker runs on,
  with the reason, or "none fits". Take, in this order: one an authority file requires (it
  cannot start there: stop and ask), one the profile prefers, the one
  `tt_resolve.sh --host <worker's host>` names, another installed one after
  reading it and naming it (SPEC R31; ask the user first when it acts outside the
  repository, or before its mapping is stored), the fallback.
  Check the worker's report against its log where there is one; else
  `not verified`.
- Handoff: every task card states goal, file scope, constraints, the
  authority files that govern it, acceptance criteria, the test command,
  and the branch plus base commit. The worker confirms `git rev-parse HEAD`
  matches the base commit before starting.
- Contract protection: no agent changes authority files, acceptance
  criteria or tests to make work pass (no deleted asserts, loosened checks
  or new skips). If one seems wrong, stop and ask the user.
- Findings from any vendor are claims (Evidence); report each as
  "<vendor>: X (verified | not verified)".
- Integration: the merge rule in Enforcing permissions holds for every
  vendor; push, PR and any merge into the default branch are HALT.
- One host is enough. The other vendor missing (not installed, not logged in,
  out of quota, no consent, a role not mapped to it) is an ordinary state, not
  an error: `tt_run.sh` says so (exit 4, or 2 for consent and roles) and
  leaves that vendor alone for an hour, after a lost connection for 5 minutes.
  Say it once in one line. Its roles
  run on the host in a fresh-context subagent, on a different model where the
  host has one, labelled "not cross-vendor checked". No gate, plan or done
  command waits for the other vendor, and no question is parked for it.
- An answer counts only with exit 0. Exit 3 (nothing usable came back) is
  handled like 4 for that task. `tt_run.sh receipt` tells whether a review
  still fits the change (`valid`, `stale`, `unchecked`); a stale one is not
  quoted as a check.
- Lead out of quota: keep the active plan's Progress current after every
  step, so the user can resume with the other vendor as Lead (its
  adapter). Both out → HALT; state is already in files and git.

## Open experiments

The role-to-model mapping in the profile is provisional until these are
measured. Two separate experiments, so one does not confound the other.
Published evidence (cross-model code revision on single-function
benchmarks) does not transfer directly: there the reviewer rewrote the
program; here reviewers only report.

- **R, Reviewer.** Freeze one real diff with known, verified defects
  (plus a few seeded ones). Arms: no review; Builder self-review in the
  same context; same-model review in a fresh context; cross-model review
  in a fresh context. Same task card and effort, findings only, 2-3 runs
  per arm. Measure verified defects, false positives, severity, tokens,
  time. Disputed findings are graded by the user without knowing the arm.
- **T, Test-author.** Same authority and contract, worktree at the commit
  before the implementation. Arms: one model per vendor, 2 runs each.
  Measure whether the suite fails on the frozen buggy commit (its known
  defects as natural mutants), tests that contradict the contract, and
  acceptance criteria covered.

Small samples: report counts, never "better". Update this file with the
result.
