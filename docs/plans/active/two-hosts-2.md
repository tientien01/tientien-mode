# Milestone contract: the other host builds, and the Lead can change host

Date: 2026-12-31

## Status

Waiting for Gate 1 (Q1). Nothing built, no session started. Waves 2, 3 and 4 of the
[two hosts contract](two-hosts.md), whose words, base rule and evidence hold here too.
Size: large. Risk: high (an outside agent writes files; authority text). Written by one
agent. No independent review yet: that is step 1.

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
6. With one host missing, building and handover still end without an error.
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

- Before the start the Lead writes the card and a failing acceptance check, and commits
  both. The card names the files; the launcher refuses a writer without `--allow`.
- One outside writer at a time: the launcher refuses a second one while the first runs.
- Codex builds for Claude: with its sandbox, as today. It may run the check; the Lead's
  own run is what counts, since a sandbox can stop tools such as `uv`.
- Claude builds for Codex, only after Q2: no shell, edits in its worktree only. The
  Lead runs the check. Codex's user approves the start each time, as for a review.
- After the run: the guard, then the Lead reads the diff, runs the check in the
  worktree, commits there and merges into the feature branch. A failed check goes back
  once with its output; after that the Lead does the part itself.
- The real part is `tt_lead.sh` of wave 3: one new script with its own test file.

Files: `S/scripts/tt_run.sh`, `S/scripts/tt_guard.sh`, `S/roles/builder.md`,
`S/references/agents.md`, `S/adapters/`, `S/catalog/bricks.yaml`, `tests/`.

### Wave 3 — Change host in the middle

- `tt_lead.sh take | show | release` keeps a mark in `.tientien/state/` of the main
  folder: host, session, branch, plan, time. It is personal, never committed.
- Session start shows the mark. A session that finds another Lead's mark asks the user
  one question before its first write. `release` at a pause means no question. After a
  crash the question comes once. An old mark is never taken over in silence.
- This is a mark, not a lock: it prevents nothing by itself.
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

- Tests first, each seen red. After each wave: `tt_guard.sh` compares the files with the
  lists above, an independent review reads the diff, the done command passes. At most
  two review-fix rounds.
- Also changed: `GLOSSARY.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md` (the line on
  current plans), `scripts/doctor.py`, `docs/plans/`, `docs/decisions/log.md`,
  `docs/milestones/`, `docs/research/prior-art.md`, `evals/`, and the text below.
- **Runs:** at most 18 Codex and 16 Claude sessions, each Claude one capped at USD 1 as
  the CLI counts it, so at most USD 16. Synthetic code first; then the real part and the
  reviews. At the limit the rest is reported as not run.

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
  2.1.358 on this Windows machine. The launcher refuses when the flag is missing.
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

- [ ] 2026-12-31 — Q1 (Gate 1): this contract, with the text above and the run limit.
  Options: (a) all of it, with the stop at Q2; (b) the same without the stop: when every
  row of the probe passes, Claude may build at once; (c) wave 3 only: no new permission,
  fewer runs. Recommend (a): the stop comes early and is the only one before the push,
  unless wave 4 finds a need. Against: you are needed once more. Blocks: everything.

## Progress

- [x] 2026-12-31: contract written; launcher, hook, Claude Code docs and flags read.
- [ ] Next: Q1, then step 1.
