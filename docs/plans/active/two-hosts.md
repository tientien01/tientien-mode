# Milestone contract: Claude Code and Codex work together

Date: 2026-12-31

## Status

Active: waves 0 and 1, approved by the user on 2026-12-31 (Q1). It turns
the [host coordination study](../backlog/host-coordination.md) into work; the study keeps
the reasons and the detailed cases. Size: large. Risk: high (code goes to a
second provider, sandboxes, the guard, authority text). Second version, after an
independent review and a look at how others do it.

## Outcome

One host leads and writes. The other one helps where a second model pays off:
it questions the plan, finds defects, gives a diagnosis when the Lead is stuck, or
builds one separate part. The user can change host in the middle. Nothing counts as
checked unless a check could have failed.

**Words.** *Host*: the program the user's main session runs in, with the subagents
that program starts itself. *Lead*: that main session. *Outside worker*: a separate
session of the other vendor, started through `tt_run.sh` for one task card.

**Non-goals:** a server, a dashboard or a chat between agents; agents that divide
the work among themselves; a third vendor; a claim that two models are better than
one; full access for any agent; a release (asked separately).

**Done when**

1. Each defect in the table below has a test that fails before the fix and passes after.
2. In both directions an outside worker started by the Lead returns a usable result
   with its model and the change it read, and nothing outside its copy changed.
3. The comparison of wave 1 is recorded, whatever it shows, and the default follows it.
4. One part built by an outside worker is in the feature branch and passes the check.
5. Work stopped on one host is finished on the other from the files alone, both ways;
   with both sessions open, the second one asks before it takes over.
6. With one host alone (the other not installed, not logged in, without a subscription
   or out of quota) every route still ends: no error, one line that says it, the role
   done by the host, no gate waiting. Shown by tests in both directions and by one live
   run on each host with the other one made unavailable.
7. Parallel writers, the skill index, sub-leads and messages each have a decision
   with a number.
8. `bash scripts/check.sh` passes, CI is green after a push the user allowed, and
   each wave has its report in `docs/milestones/`
   ([003](../../milestones/003-hai-host-mot-minh-van-chay.md) for waves 0 and 1).

## What the review found

An independent agent in a fresh context (same model family, so shared blind spots are
possible) attacked the first version and the shipped scripts. "Measured" rows were run
in a synthetic repository with a stand-in for Codex; those marked * the Lead repeated.

| ID | Defect today | Label | Fixed in |
|---|---|---|---|
| D48 | A review that says nothing passes: the worker only exits, `tt_run.sh` prints `ok` and returns 0 | measured * | 0a |
| D49 | A Builder's work never reaches the Lead: `worker.md` forbids the commit, `agents.md` merges the branch, git says `Already up to date` | measured * | 0a |
| D50 | The guard sees one worktree only. A worker wrote into the main folder, and another left a commit to protected tests on its branch and a git hook; both `ok, 0 files touched` | measured * | 0b |
| D51 | No time limit, and stopping the launcher leaves the worker running; it wrote a file afterwards, unchecked | measured * | 0a |
| D52 | The throwaway copy can be incomplete without an error (a nested repository was left out), and takes untracked `.env.*` files | measured | 0a |
| D53 | A role mapped to `claude` alone still starts Codex, without a model * . A worker can start `tt_run.sh` again. A submodule passes as a linked worktree. `diff.noprefix` stops the Skeptic | measured | 0a |
| D54 | `claude-opus-5-6` in `roles` is written to the agent file as `model: opus-5-6`; whether Claude Code accepts that is not known | measured * / guess | 0a |

Faults of the first version of this plan, now changed:

- It gave Codex one job, reviewing, which is the pairing with the weakest evidence.
- It built the handover for one open session only; two Leads could overwrite Progress.
- Claude was given the Skeptic role without the shell that role needs.
- It invented a value `other`, which version 0.8.0 stops on. Not needed: a role already
  takes a list with a model per vendor, `reviewer: [codex:<model>, claude-<model>]`.
- "A worker claiming approval is refused" had no mechanism.
- One seeded defect showed that a review runs, not that it is worth its price.

## How others do it

Sources and limits: [prior art 4.16](../../research/prior-art.md#416-two-vendors-together).

| Pattern | Evidence | Here |
|---|---|---|
| One writer, others add intelligence | Cognition's experience, with Claude and GPT together | The base rule |
| The other model reviews code | Mixed. Rewriting by the reviewer made strong drafts worse; in a large repository the gain appeared only when bad comments were filtered out | Findings only, for hard or risky changes, each one proved before it is applied |
| The other model questions the plan before code | Several public tools, no measurement found | Tried in wave 1, cheap: no code to undo |
| Codex builds, Claude plans and reviews | One study had its largest gain in this order, with older models and short tasks | Wave 2 |
| Equal agents with a shared file and locks | Failed at Cursor | Not built |
| Many parallel writers | Works for separable work with a planner above | Wave 4, only when needed |

## Plan

The yes to this file covers waves 0 and 1. Waves 2 to 4 touch permissions or
integration, so each opens Gate 1 again (R30), with its exact text, files and run
limit, once the wave before it has given numbers. (`S/` is `skills/tientien-mode/`.)

### Wave 0 — Make the ground hold (no live run)

**0a. The launcher** (D48, D49, D51 to D54).

- The worker's last message is captured. No message, or one without the agreed ending
  (`findings: <n>`, or `result: done | blocked`), is `unchecked`, never `ok`.
- A time limit, 30 minutes unless given. Stopping the launcher stops the worker and its
  children; the run is recorded as `unchecked`.
- Every role that only reads or runs gets a throwaway copy. A copy error stops the
  launch. No ignored file, no `.env*`, no link that leaves the copy.
- A receipt in `.tientien/state/`: role, vendor, model as reported by the run, base
  commit, hash of the copied tree (new files included), result. `tt_run.sh receipt`
  answers `valid` or `stale`.
- After the guard passes, the Lead commits the writer's change in its worktree and then
  merges. `worker.md` and `agents.md` say the same thing.
- A launcher started by a worker refuses. A role not mapped to the vendor refuses.
- The other vendor missing is an ordinary end, not an error: one line, then the host
  does the role in a fresh context. It is not tried again for an hour.
- In solo it refuses without `--user-asked`. An agent could still pass that flag or call
  the other program directly: the flag leaves a trace, it is no wall.

**0b. The guard** (D50, and D44 as far as it reaches).

- Snapshot and check also cover the main folder, all branches and tags, the git hooks
  and the git config, not only the worker's files.
- A worker may never change the plan folder, the profile, the decisions or an authority
  file, whatever its card allows. So a worker cannot record an approval. A sentence in
  its report that claims one is text, and only the user's message opens a gate.
- An ignored file named by `--protect` is compared too (D44).
- It still reports after the fact. What prevents a write is the sandbox.

**0c. Small faults on the way** (D28, D42): the profile holds the consent and the
roles, so a value in it is read as YAML reads it, or refused with a clear message.

Files: `S/scripts/tt_run.sh`, `S/scripts/tt_guard.sh`, `S/scripts/tt_check.sh`,
`S/scripts/gen_roles.sh`, `S/worker.md`, `S/roles/`, `S/references/agents.md`,
`S/adapters/`, `tests/`, `scripts/doctor.py`, `GLOSSARY.md`, `CHANGELOG.md`,
`docs/plans/active/known-defects.md`. An independent review follows 0a and 0b.

### Wave 1 — A second opinion that is worth it

**1a. Claude leads, Codex advises.** One launcher, three uses, all read-only:

| Use | When | What comes back |
|---|---|---|
| Question the plan | Large or high-risk work, before the user's Gate 1 | Gaps and wrong assumptions, each with the file or rule it rests on |
| Review the change | High risk, or a large change; not small or simple work | Findings with evidence, never a patch |
| Diagnose | After two failed fixes | A cause and how to prove it |

The Lead proves a finding (a failing test, a broken rule with its path) before it
changes anything, applies one at a time and reruns the check. A finding that cannot be
proved is listed for the user, not applied.

**1b. Codex leads, Claude advises.** First a probe: can Codex start `claude -p` when the
user approves that one command? If only full access makes it work, stop and report.
Claude gets `Read`, `Grep` and `Glob` in the copy: no shell, no edit, no plugins, no
connected tools. The launcher puts the filtered diff in the prompt. Only the Reviewer
role; the Skeptic must run commands, so there it stays on Codex in a fresh context.

**1c. Is it worth it?** Three small changes with known content: two with three seeded
defects each, one clean. Each is reviewed twice by a fresh session of the Lead's own
vendor and twice by the other vendor. Counted: defects found, false findings, defects
only one of them found, time, reported cost. This shows a tendency, not a proof.

| Result | Default for the review |
|---|---|
| The other vendor finds seeded defects its rival missed, without more false ones | The other vendor, for high-risk and large changes |
| No such defect, or more false findings | A fresh session of the same vendor; the other only when the user asks |

Files: those of 0a, `S/catalog/bricks.yaml`, `S/adapters/second-model/anthropic.md`
(new), `S/adapters/hosts/`, `S/fallbacks/plan/`, `S/fallbacks/review/`,
`S/fallbacks/root-cause/`,
`S/templates/profile.yaml`, `.tientien/profile.yaml`, `evals/`,
`docs/research/prior-art.md`, and the authority text below.

**Runs.** At most 18 Codex and 10 Claude sessions, each Claude session capped at USD 1 as
the CLI counts it. Synthetic code first, then one real diff of this repository. When the
limit is reached the rest is reported as not run.

### Wave 2 — The other host builds one part (own Gate 1)

One outside writer at a time, in its own worktree, on a part with its own files and its
own test. The Lead wrote the card and the acceptance check first, reads the diff,
commits and merges. Tried both ways: Codex builds for Claude, Claude for Codex. A Claude
writer needs a shell and has no wall around it on Windows as far as we know; that is
measured first, and without one Claude does not build for Codex.

### Wave 3 — Change host in the middle (own Gate 1)

- The plan names its Lead (host, session start) and its branch. A session that finds
  another Lead asks the user before it writes. This is a mark, not a lock: locks held by
  agents failed elsewhere.
- Tried in both directions, before and after a check, with an uncommitted change, and
  once with both sessions open.
- D39: the session state is also shown from a subfolder. The gap left by H0: what to do
  with a plan that has finished steps and no logged yes. Proposed: ask once, log it.

### Wave 4 — Only if the numbers ask for it (own Gate 1 for anything built)

| Piece | Built only when | Otherwise |
|---|---|---|
| Parallel writers (H2B, H3) | In wave 2 two parts without a shared file waited for each other | One writer at a time |
| Skill index (H0C part 2) | Two fitting skills missed although the card names them, on Codex 0.180.0 | The card is enough |
| Sub-leads (H4) | The Lead was the bottleneck in both tasks of wave 2 | A flat team |
| Messages (H5) | A handover through files lost something in wave 3 | Files are enough |

Role contracts for Verifier and Sub-lead (H1B) are written when a wave uses them.

### After every plan

The guard compares changed files with the list; an independent review reads the diff;
the done command passes; one commit per logical step. At most two review-fix rounds.

## Text to approve

The only authority text this yes covers. Another word opens Gate 1 again.

- R19, added: "When a role's list in the profile names both vendors, the Reviewer uses
  the vendor that is not the Lead's, if consent and the wave's measurement allow it;
  otherwise it runs on the host in a fresh context, labelled "not cross-vendor checked".
  A worker started on another vendor starts no agent itself. Its run leaves a receipt
  with the model, the base commit and a hash of what it read; without a usable result it
  counts as unchecked, and when the change differs it no longer counts. The Lead
  commits a writer's change after the guard passes. No worker changes the plan, the
  profile, the decisions or an authority file."
- R35, added: "A role sent to a second provider reads a copy that holds no file git
  ignores and no `.env*` file. This keeps such files out of the copy; it is no wall
  against an absolute path."
- 5.2, new row: "Claude (as second model) | Reviews only, started from Codex through
  `tt_run.sh`; starts only per mode rules and the profile's data consent (R35)". Added
  only after the live runs of 1b pass.

## What the user would notice

| Choice | Chosen here | Instead of |
|---|---|---|
| When the other host is used | Hard or risky work, and when stuck | Every change: more time and quota, and no gain measured on simple work |
| Who decides on a finding | The Lead, with proof; the rest goes to the user | Applying all: in one experiment that cancelled the whole gain |
| Claude as reviewer | Reads only, cannot run tests | A shell it could write with |
| Consent | In the shared profile, so it holds for everyone who clones this repository | Each person's own setting, which R37 does not allow today |
| Codex starting Claude | Codex asks the user each time | A standing permission |
| Solo mode | The launcher refuses unless told the user asked | A reminder only |

## What the agent may decide alone

Names, file layout inside the lists above, test design, prompts, wording outside the
authority files, fixes for defects a run shows, and stopping early.

It may use `--dangerously-bypass-hook-trust` and `--approve-for-me` of Codex only in
temporary synthetic repositories, with this checkout's hooks. Never full access.

It stops and asks for: push, pull request, merge, tag, release; a path or a run beyond
the lists; the Gate 1 of waves 2, 3 and 4; a change to the user's own Codex or Claude
settings; a probe that needs a looser sandbox.

## Risks And Recovery

- **Code reaches a provider by mistake.** Synthetic repositories first; consent is one
  line in the profile, and removing it stops every later run through the launcher. What
  was sent cannot be taken back. The guard hook does not see `codex exec` or `claude -p`
  typed directly (measured *); the rule against it is text.
- **Codex cannot start Claude.** 1b ends with that result; the other direction stays.
- **The second opinion is not worth it.** Then 1c says so and the default stays with one
  vendor. Waves 0 and 3 are useful anyway.
- **Quota runs out.** The runs stop, the plan keeps the state, nothing is retried.

Not checked by any run here: how it feels in the Codex or VS Code window, and macOS
sandboxes. Not part of this plan: D19 (step E) and D30 (this repository's log only).

## Decisions

- 2026-12-31 (user): finish the host coordination plan, tested by the agent through
  the command lines, with one contract. It goes ahead of step E.
- 2026-12-31 (user): approved wave 1 of the first version, nothing to be started yet;
  then asked for better ways to combine the hosts, an unbiased review, and its fixes in
  this plan. Wave 1 is different now, so it is asked again (Q1).
- 2026-12-31 (auto): the ground before the live runs. A review that passes when it is
  empty would make every later result worthless.
- 2026-12-31 (auto): no value `other`; the list a role already takes does the same.
- 2026-12-31 (auto): one outside writer before the handover and before parallel
  writers: it uses the second host for real work with one new risk at a time.

## Needs your input

- [x] 2026-12-31 — Q1 (Gate 1 of waves 0 and 1): this contract, with the text above,
  consent for `openai` and `anthropic`, and the run limit of wave 1. Options: (a) both
  waves; (b) wave 0 only: no code leaves the machine; (c) no. Recommend (a): wave 0
  comes first in any case, and synthetic code goes before real code. Against: 1b may turn
  out impossible, and consent covers uncommitted work too. Blocks: everything.
  Answered 2026-12-31 (user): (a), and one host alone must run smoothly when the other
  has no subscription (Done when 6). "duyệt đợt 0 và đợt 1, bắt đầu làm đi".

## Progress

- [x] 2026-12-31: first version (7a37f5e).
- [x] 2026-12-31: outside sources read, independent review, main defects reproduced,
  second version.
- [x] 2026-12-31, wave 0 (f5cb093): D48 to D54, D28, D42, one host alone. Reviewed by a
  fresh Claude agent (12 findings) and by Codex through the new launcher (12). Five were
  the same. All confirmed ones fixed, each with a test. The worst: the cleanup ran `git
  worktree prune`, which drops worktrees that are away for the moment. Not fixed: a
  process id reused within one second of the stop (Codex, inferred, very unlikely).
- [x] 2026-12-31, 1b probe: inside Codex's sandbox Claude gets no connection; the same
  command, approved alone, answers. No setting changed.
- [x] 2026-12-31, 1c, two runs each, `gpt-6.3-astra` and `claude-opus-5-6`:

  | Change | Fresh Claude | Codex |
  |---|---|---|
  | a, 3 seeded defects | 3, 3 | 3, 3 |
  | b, 3 seeded defects | 3, 3 | 3, 3 |
  | clean | 0, 0 | 0, 0 |
  | time | 7 to 9 s, no shell, diff in the prompt | 56 to 65 s, once 210 s |
  | reported cost | USD 0.04 to 0.06 a run | subscription, not reported |
  | wave 0, a real change, one run each | 12, 7 of them only here | 12, 7 of them only here |

  The seeded ones were too easy: both hit the ceiling, so they say nothing about who
  is better. By the table of 1c the default stays a fresh context on the host. The real
  change points to adding the other vendor on high risk, which the risk tiers already
  asked for. One run each, and the Claude reviewer there had a shell.
- [x] 2026-12-31, live, one run each, synthetic code (Codex 0.180.0, Claude Code 2.1.358):

  | Run | Seen |
  |---|---|
  | Codex leads, Claude reviews | One command approved, answer usable, receipt `valid`, the three seeded defects found and proved by the Lead, no file changed. The approval came from Codex's automatic reviewer, not a person |
  | Codex alone, Claude missing | Exit 4 once, a fresh Codex reviewer instead, three of three defects, labelled "not cross-vendor checked" |
  | Claude alone, Codex missing | The same: exit 4 once, a fresh subagent, three of three, the label |
  | Codex questions a plan with two seeded gaps | Both found, and two more that hold (an unknown product, a weak test) |

  "Missing" was a command that does not exist. A quota or login error was tested with
  stand-ins only: their wording is taken from what is known, not from a real one.
- [x] 2026-12-31: the first of these runs showed that `receipt` failed inside Codex's
  sandbox, which keeps `.git` read-only; it writes nothing there now.
- [x] 2026-12-31, second review, by Codex, of what came after f5cb093: 8 findings, all by
  reading. Seven fixed, five of them ones that could give a false "ok" or send too much.
  Kept: with `lead: [codex, claude]` the profile check asks for no consent, since each
  is its own host; the launcher still does.
- Not run: a real diff of this repository read by Claude through the launcher (the limit
  of Claude sessions was reached), and a third review of these last fixes.
- Sessions used: 12 of 18 on Codex, 10 of 10 on Claude.
- [ ] Next: push and pull request when the user says so; then Gate 1 of wave 2.
