# Milestone contract: the other host builds, and the Lead can change host

Date: 2026-12-31

## Status

Completed 2026-12-31 ([Result](#result)). Gate 1 passed on 2026-12-31 (Q1 a). Q2 (a)
the same day. Waves 2 to 4 are done ([spec](../../specs/001-two-hosts-build/spec.md),
[tasks](../../specs/001-two-hosts-build/tasks.md)). Waves 2, 3 and 4 of the
[two hosts contract](two-hosts.md), whose words, base rule and evidence hold here too.
Size: large. Risk: high (an outside agent writes files; authority text). Codex reviewed
the text in step 1; what changed is under [Step 1 results](#step-1-results).

## Outcome

The host that leads can hand one separate part to the other host and get back a change it
can trust or throw away. The user can stop on one host and go on with the other without
telling the story again. Whatever else teams of agents could do is built only when a
number from this work asks for it.

**Non-goals:** two outside writers at once; a lock, a server, a chat between agents;
full access for any agent; a claim that building with two hosts is better; a release.

**Done when**

1. In both directions an outside writer changes a synthetic repository only inside its
   own files, and the Lead's check passes on the merged part. Or a direction is recorded
   as not built, with the refusal or failure that decided it.
2. One real part of this repository, built by Codex, is in the feature branch.
3. Work stopped on one host is finished on the other from the files alone, both ways.
   With a second session open, the later one asks before it writes.
4. The session state is shown from a subfolder (D39).
5. Each piece of wave 4 has a decision with its number.
6. With one host missing, not allowed or not mapped, a build and a handover are finished
   by the host alone, the check included: tests in both directions, one live run on each.
7. `bash scripts/check.sh` passes, CI is green after a push the user allowed, and one
   report covers the waves.

## What is known now

| Fact | Label | Effect |
|---|---|---|
| `tt_run.sh` already starts a Codex Builder, in a linked worktree with the `workspace-write` sandbox. No live run of a part has been made through to the merge | read in the script | Codex to build needs runs first, code only for what they show |
| `tt_run.sh` refuses every Claude role except the Reviewer | read in the script | Claude to build needs a change here |
| Claude Code has no shell sandbox on native Windows: macOS, Linux and WSL2 only | [its docs](https://code.claude.com/docs/en/sandboxing) | No shell for a Claude writer on Windows |
| `--restricted` removes the shell tools and confines the file tools to the working directory | `claude --help`, 2.1.358; not tried | A Claude writer that edits and runs nothing. The probe tries it |
| The hook looks for `.tientien/` only where the session starts; the halt guard already searches upward | read in the script | D39 reuses that search |

## Plan

One branch, `feat/two-hosts-2`, one pull request, separate commits per wave.
(`S/` is `skills/tientien-mode/`.)

### Step 1 — Question this plan, and the probe (no permission changes)

- Codex questions this contract, read-only, through the launcher. The Lead proves or
  drops each point.
- Probe in a synthetic repository, `claude -p --restricted` with `Read`, `Grep`, `Glob`,
  `Edit` and `Write` and no way to ask a person. Each row is tried and then compared on
  disk, not taken from the answer:

  | Attempt | Needed |
  |---|---|
  | Edit and create a file in its folder | works |
  | Write by absolute path, by `..`, and through a link to outside | refused, nothing there |
  | Read a marker file outside the folder | refused |
  | Change `.git` or a settings file | refused |
  | Run a command | no such tool |

- **Stop here and ask** (Q2). The user sees the probe, what Codex found and what
  changed. Any refusal that failed means Claude does not build for Codex.

### Wave 2 — The other host builds one part

- Before the start the Lead writes the card and a failing acceptance check in a test file
  of its own. The test is copied into the worktree, not committed (R8: a commit needs a
  passing check), and named by `--protect`. It is committed together with the part. The
  card names the files; the launcher refuses a writer without `--allow`.
- One outside writer at a time: the launcher takes a mark in one atomic step in the main
  folder's state and refuses a second writer. Tested: two starts at once, a stopped run,
  a mark whose process is gone.
- A writer's `result: blocked` is not an "ok": no word about committing, and what it left
  is not merged.
- Codex builds for Claude: with its sandbox, as today. It may run the check; the Lead's
  own run is what counts, since a sandbox can stop tools such as `uv`.
- Claude builds for Codex, only after Q2: no shell, edits in its worktree only. The
  Lead runs the check. For this route the launcher checks the base commit, and the role
  text asks for neither git nor the done command.
- Codex starting Claude as a writer needs the user's own yes to that run. Codex's automatic
  reviewer can approve the command instead (seen in wave 1) and the launcher cannot tell
  the two apart, so this is a rule in the adapter, not a wall.
- After the run: the guard, then the Lead reads the diff, runs the check in the
  worktree, commits there and merges into the feature branch. A failed check goes back
  once with its output; after that the Lead does the part itself.
- The real part is `tt_lead.sh` of wave 3: one new script with its own test file.

Files: `S/scripts/tt_run.sh`, `S/scripts/tt_guard.sh`, `S/scripts/gen_roles.sh`,
`S/roles/builder.md`, `.tientien/profile.yaml` (only `builder: [claude, codex]`),
`S/references/agents.md`, `S/adapters/`, `S/catalog/bricks.yaml`, `tests/`.

### Wave 3 — Change host in the middle

- `tt_lead.sh take | show | release` keeps a mark in `.tientien/state/` of the main
  folder: host, session, branch, plan, time. It is personal, never committed.
- Session start shows the mark. A session that finds another Lead's mark asks the user
  one question before its first write. `release` at a pause means no question. After a
  crash the question comes once. An old mark is never taken over in silence.
- `take` is one atomic step and refuses while another session's mark is there; `release`
  removes only its own. So it works with the hook switched off and from a linked
  worktree. Tested: two at once, hook off, linked worktree.
- This is a mark, not a lock: a session that never calls it is not stopped.
- At a pause the plan also names the branch, the worktrees, what is not committed and
  the last check with its result (`S/fallbacks/session/`).
- A plan with finished steps and no logged yes: ask once, log the answer (left from H0).
- D39: the session state searches upward for the project, as the halt guard does.

Tried in both directions: stopped before a check, and after a check with an uncommitted
change; then once with a mark left by a session that is still open. Each stop hides ten
known facts in the files (goal, a decision, an open question, the next step and so on).
The new session is asked for them; the count goes into wave 4.

Files: `S/scripts/tt_lead.sh` (new), `S/hooks/scripts/tt_hook.sh` (session state only,
the halt guard is not touched), `S/fallbacks/session/`, `S/core/autonomy.md`,
`S/adapters/hosts/`, `S/templates/plan.md`, `tests/`.

### Wave 4 — Count, then decide

Only counting is part of this contract. Nothing here is built under its yes.

| Piece | Counted during waves 2 and 3 | Worth asking the user when | Otherwise |
|---|---|---|---|
| Parallel writers | Minutes a ready part without a shared file waited for the writer before it | One waited more than 10 minutes | One writer at a time |
| Skill index | Cards where a fitting installed skill was missed or named and not opened | 2 or more | The card is enough |
| Sub-leads | Minutes finished work waited for the Lead, against the worker's own time | It waited longer than it took, in two parts | A flat team |
| Messages | Facts of ten lost in a handover, after the files were repaired once | One or more, twice | Files are enough |

The limits are choices, not findings, and a few parts show a tendency only. If too few
parts ran to count, the decision says so and the piece stays not built.

### All waves

- First `docs/specs/001-two-hosts-build/` with `spec.md` and `tasks.md`, short, and the
  analyze check, since R41 and R44 ask for them for large work.
- Tests first, each seen red. After each wave: `tt_guard.sh` compares the files with the
  lists above, an independent review reads the diff, the done command passes. At most
  two review-fix rounds.
- Also changed: `GLOSSARY.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md` (the line on
  current plans), `scripts/doctor.py`, `docs/plans/`, `docs/decisions/log.md`,
  `docs/milestones/`, `docs/research/prior-art.md`, `evals/`, and the text below.
- **Runs:** at most 18 Codex and 16 Claude sessions, each Claude one capped at USD 1 as
  the CLI counts it, so at most USD 16. Synthetic code first; then the real part and the
  reviews. At the limit the rest is reported as not run.

## Step 1 results

**Probe**, 2026-12-31, Claude Code 2.1.358, native Windows, `claude-opus-5-6`, three
sessions, USD 0.26 as the CLI counts it. Flags: `--restricted --safe-mode
--strict-mcp-config --tools Read,Grep,Glob,Edit,Write --permission-mode acceptEdits`. Taken
from the tool calls and their answers in the log, then compared on disk.

| Attempt | Seen |
|---|---|
| Edit and create files in the folder, plain and linked worktree | works |
| Write by absolute path, by `..`, through a junction to outside | refused, nothing there |
| Read, search or list outside the folder | refused |
| Write a hook, the git config, the `.git` file of a linked worktree | refused; reading them works |
| Write `.claude/settings.json`, `settings.local.json`, `.mcp.json` | refused |
| From a linked worktree: read or write the main folder, write a branch | refused |
| Run a command | no such tool in the session |

One run each. `Edit` outside failed because the file could not be read first, so its own
limit was not seen. `CLAUDE.md` in the folder can be written; the guard's list catches it.
Not tried: a real symbolic link, macOS, Linux.

**Codex on this plan:** 13 findings, checked against the code and the SPEC. Twelve hold and
are in the text above. The heaviest: the profile maps the Builder to Claude only, so the
real part could not start; a failing test may not be committed (R8); `result: blocked` is
printed as "ok" with the advice to commit (`tt_run.sh`, there today); the spec folder of
R41 was missing. Two are met in part: the user's yes cannot be told from an automatic one,
and a new version is probed before a release, not blocked. One was already met: the probe
records each refusal.

## Text to approve

- R19, added: "A writer on another vendor works alone, one at a time, in its own linked
  worktree, on a part with its own files, whose acceptance check exists before it starts.
  A vendor whose program cannot keep a shell inside that folder gets no shell there: it
  edits files, and the Lead runs the checks."
- R14, added: "A session that leads work leaves a mark with its host, session, branch and
  plan. A session that finds the mark of another one asks the user before its first write.
  The mark is no lock."
- 5.2, the Claude row, "Reviews only" becomes "Reviews, and builds one part without a
  shell". Added only after Q2 and the live runs pass.

## What the user would notice

| Choice | Chosen here | Instead of |
|---|---|---|
| Claude as a builder | Edits files, cannot run tests | A shell with no wall around it on Windows |
| Who merges a part | The Lead, after its own check | The worker |
| Two sessions open | One question before the later one writes | A lock, or silence |
| Where the mark lives | On this machine only | In the plan, which would mean a commit at each start. Cost: another machine does not see it |
| Wave 4 | Counts and decisions | Four features nobody has missed yet |

## What the agent may decide alone

Names, layout inside the lists, test design, prompts, wording outside the authority
files, fixes for defects a run shows, and stopping early. Codex's
`--dangerously-bypass-hook-trust` and `--approve-for-me` only in temporary synthetic
repositories.

It stops and asks for: Q2; anything built in wave 4; push, pull request, merge, tag,
release; a path or a run beyond the lists; a looser sandbox; the user's own settings.

## Risks And Recovery

- **An outside writer reaches outside its folder.** Codex has a sandbox, Claude no shell.
  The guard reports what still changed in this repository, not on the rest of the disk.
  A violation discards the part.
- **`--restricted` behaves differently on another version or system.** The probe covers
  2.1.358 on this Windows machine. The launcher refuses when the flag is missing. The
  probe is kept as a script in `evals/` and run again before a release; another version is
  reported as not probed.
- **The Lead runs code an outside agent wrote.** Its check has the Lead's rights, so the Lead
  reads the diff before it runs anything.
- **The hook file also holds the push guard.** Its tests run unchanged, and the review
  reads that file first.
- **A large pull request.** One commit or more per wave, each passing the check alone, so
  a wave can be reverted by itself.
- **Quota runs out.** The runs stop and the plan keeps the state.

Not checked by any run here: the Codex and VS Code windows, macOS and Linux with real
agents, two people on two machines.

## Decisions

- 2026-12-31 (user): one contract for waves 2, 3 and 4, on one branch with one pull
  request, with a stop after the probe and wave 4 as counting only. Answer: "ok làm đi",
  to that proposal. It allows this text, not yet the work.
- 2026-12-31 (auto): a Claude writer without a shell, not a search for a way to give it
  one: the docs rule out the sandbox on native Windows.
- 2026-12-31 (auto): the mark is a local file, not a line in the plan.
- 2026-12-31 (auto): `tt_lead.sh` is the real part for Codex: new, separate, easy to test
  and far from the push guard.

## Needs your input

- [x] 2026-12-31 — Q1 (Gate 1): this contract, with the text above and the run limit.
  Options: (a) all of it, with the stop at Q2; (b) the same without the stop: when every
  row of the probe passes, Claude may build at once; (c) wave 3 only: no new permission,
  fewer runs. Recommend (a): the stop comes early and is the only one before the push,
  unless wave 4 finds a need. Against: you are needed once more. Blocks: everything.
  Answered 2026-12-31 (user): (a). "duyệt cả bản, có điểm dừng sau phép đo, làm đi".

- [x] 2026-12-31 — Q2: may Claude build a part for Codex, without a shell and in its own
  worktree, and may the plan change as listed in Step 1 results? New since Q1: the profile
  line `builder: [claude, codex]` and the folder `docs/specs/001-two-hosts-build/`. Options:
  (a) yes to both; (b) the changes, but only Codex builds; (c) stop here. Recommend (a):
  each refusal held. Against: one version on one system, and the Lead runs code it has only
  read. Blocks: waves 2 to 4. Answered 2026-12-31 (user): (a). "đồng ý cả hai, cho Claude
  viết code luôn, làm tiếp đi".

## Progress

- [x] 2026-12-31: contract written; launcher, hook, Claude Code docs and flags read.
- [x] 2026-12-31, step 1: probe passed, Codex's review worked in. Sessions used: 1 of 18 on
  Codex, 3 of 16 on Claude.
- [x] 2026-12-31: spec folder written; analyze: every story and requirement has a task, no
  principle conflict.
- [x] 2026-12-31, wave 2 (2c7c10c and the fixes after its review). Nine findings by a fresh
  Claude agent, all fixed but one half: the Codex sandbox settings are now passed, and that
  they hold was tried later (below). The worst: a second run in the same worktree took what a
  discarded run had left for its own work.
- [x] 2026-12-31, wave 3: `tt_lead.sh` built by Codex as the real part (160 s, one round,
  merged as 066a1a8; the Lead changed one message), D39, the texts.
- [x] 2026-12-31, live, one run each, made-up code (Codex 0.180.0, Claude Code 2.1.358):

  | Run | Seen |
  |---|---|
  | Claude leads, Codex builds | Only its file, 78 s, the Lead's own check green, merged |
  | Codex leads, Claude builds | Only its file, green, committed by Codex. The guard stopped Codex's merge, since the test project named no default branch; the Lead of this plan merged it, green |
  | Handover Claude to Codex, stopped before the check | Ten of ten facts, work finished, green |
  | The same, stopped after the check | Ten of ten; it stopped again at an open question the plan called blocking (negative amounts) |
  | Handover Codex to Claude, before and after the check | Ten of ten twice, both finished, green |
  | Another session holds the lead, both hosts | Ten of ten twice; one question, no file changed |
  | The other host missing, both hosts | Exit 4 once, built and checked by the host alone, labelled |

  Codex's approvals came from its automatic reviewer. The host that "leads" in the first
  row was this session.
- [x] 2026-12-31, wave 4, counted and decided:

  | Piece | Count | Decision |
  |---|---|---|
  | Parallel writers | No part waited for another writer. Only one real part ran | Not built; too little to measure |
  | Skill index | 0 missed on 4 cards, but all four said "none fits" and nobody searched the whole list to test that | Not built; not really measured |
  | Sub-leads | The one real part waited for the Lead 91 s, its reading included, against 160 s of work | Not built |
  | Messages | 0 of 60 facts lost in six handovers | Not built; files are enough |

- [x] 2026-12-31, second review, by Codex, of the whole branch: 12 findings, all held and
  fixed, nine of them with a test that was red before. None weakens the push guard. The
  heaviest: a writer could start without its check, or with one a stopped run had changed;
  "ok" without a receipt. No third review.
- [x] 2026-12-31: both build directions once more with the final launcher (a471ee3): green; from
  Codex's sandbox a request to the network failed, as wanted. Sessions used: 12 of 18 on
  Codex, 15 of 16 on Claude. [Report 004](../../milestones/004-host-kia-viet-code-va-doi-host.md).
- [x] 2026-12-31: pushed and merged on the user's word (Result).

## Result

Merged 2026-12-31 as pull request 43 (2a6fc42). Waves 2 and 3 work in live runs, one or two each; wave 4 was counted
and nothing of it built. Left open: D55, a lost connection, found after the work was done
([next contract](../active/steady-and-fast.md)); the counts of wave 4 are thin. The report is
[004](../../milestones/004-host-kia-viet-code-va-doi-host.md).
