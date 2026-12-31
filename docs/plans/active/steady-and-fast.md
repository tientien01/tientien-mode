# Milestone contract: a lost connection costs minutes, and splitting work is measured

Date: 2026-12-31

## Status

Active. Gate 1 passed on 2026-12-31 (Q1 a). Two medium plans, one approval. Risk: medium for
A (the launcher), low for B (text and a measurement). It follows the
[two hosts work](../completed/two-hosts-2.md); the terms are defined there. Written by one
agent, not reviewed: Codex questions it first (step 0).

## Outcome

When the connection or a session dies in the middle, the user loses minutes, not half an
hour, and not the reasons behind a decision. When the user wants something fast, the agent
knows from a number whether splitting it helps.

**Non-goals:** two hosts writing at once, sub-leads, messages between agents, a skill index
(each keeps its trigger in [wave 4](../completed/two-hosts-2.md#wave-4--count-then-decide));
resuming a vendor's own session; a change of `SPEC.md`; a release.

**Done when**

1. With the network cut while Codex builds, the launcher ends within 6 minutes, says "connection
   lost", keeps the partial files, and does not avoid Codex for an hour.
2. No normal run is stopped by it: a check that is silent for 8 minutes finishes.
3. A session killed in the middle is resumed by the other host with ten of ten facts,
   reasons included, both ways.
4. A table shows one agent against three on the same work: time, cost, defects.
   The rule in `references/agents.md` follows it, whatever it shows.
5. `bash scripts/check.sh` passes, CI is green after a push the user allowed, one report.

## What is known now

| Fact | Label |
|---|---|
| Network cut while Codex was building: nothing false was reported, but the launcher waited for its limit, 300 s there, 1800 s by default. It then called Codex unavailable for an hour | measured, one run |
| Codex waits 5 minutes for a silent stream and tries again up to five times; an open defect lets it wait much longer ([31376](https://github.com/openai/codex/issues/31376)) | read, others' reports |
| `claude -p` with JSON output prints nothing until it ends, so silence proves nothing there | inferred from the format; tried in A1 |
| A leading session killed after 71 s left plan, code and mark. The next host asked one question, wrote nothing, and knew eight facts of ten in full; two had lost their reason | measured, one run |
| Up to five agents in one host, writers each in a worktree, are allowed today (`references/agents.md`). How much time that saves here was never measured | read |
| Splitting helps independent work and not coupled work; asking for subagents alone gave a clear gain on one task of three | [prior art 4.17](../../research/prior-art.md#417-more-agents-at-once) |

## Plan

### Step 0

Codex questions this plan, read-only. The Lead proves or drops each point. A point that
changes a choice below goes back to the user.

### Plan A — Lose minutes, not work (medium)

- **A1, look first.** One Codex run and one Claude run with the network cut through a local
  proxy, the raw log kept. What does each print when the connection is gone, and what is the
  longest silence of a healthy run?
- **A2, the launcher.** It stops a run when the vendor's own log says the connection is gone
  and nothing has moved for a set time. If A1 finds no such line, it does not guess
  from silence alone: a long test is silent too. Then the default limit is
  lowered for that vendor, or the plan stops and asks. For Claude the output becomes a
  stream, if A1 shows that this makes the difference visible.
- **A3, what it says.** "connection lost", exit 4, tried again after 5 minutes and not after an
  hour. Files inside the card's scope stay, and the next run may go on from them, as today
  after a failed check.
- **A4, reasons first.** Before the first write the plan holds each thing the user said with
  its reason, in the user's words. Then the two killed sessions are repeated.

Files: `S/scripts/tt_run.sh`, `tests/test_tt_run.py`, `S/adapters/second-model/`,
`S/fallbacks/session/FALLBACK.md`, `S/core/autonomy.md`, `S/templates/plan.md`.

### Plan B — Fast, when it can be (medium)

- **B1, the work.** Two tasks in a made-up repository with hidden tests written first: six
  repairs in six separate modules, and one change that runs through six files.
- **B2, the runs.** Each task on Claude Code by one agent and by a Lead with three subagents,
  twice. The separate task also on Codex, both ways, twice. Same model and effort. Counted:
  minutes until the merged result passes, cost as reported, hidden tests that fail, files
  two agents touched.
- **B3, the rule.** By this table, fixed before the runs:

  | Result on a task | Rule |
  |---|---|
  | At least 30 % less time, no more defects, in both runs | Split work of that kind when the user asks for speed; say the extra cost |
  | Less, or not in both | One agent; say why when the user asks for more |

  Two runs each show a tendency only. The rule says so.

Files: `S/references/agents.md`, `S/adapters/hosts/`, `evals/`, `docs/research/prior-art.md`.

### Both

Tests first, each seen red. After each plan: `tt_guard.sh` against its file list, one
independent review, the done command, a commit. At most two review-fix rounds. Also changed:
`CHANGELOG.md`, `GLOSSARY.md`, `AGENTS.md` (the line on current plans), `docs/plans/`,
`docs/decisions/log.md`, `docs/milestones/`.

**Runs:** at most 14 Codex and 14 Claude sessions; subagents count with their Lead. A Claude
session is capped at USD 1, those of B at USD 2: at most USD 22, as the CLI counts it.
At the limit the rest is reported as not run.

## What the user would notice

| Choice | Chosen here | Instead of |
|---|---|---|
| A lost connection | One line within minutes, partial files kept | Half an hour of waiting |
| Codex after that | Tried again after 5 minutes | An hour of rest, meant for a used-up quota |
| "Make it fast" | The agent says whether it splits, and what that costs more | Always several agents |
| Several agents | The host's own subagents | A new mechanism, or two hosts at once |

## What the agent may decide alone

Names, layout inside the lists, test design, prompts, the exact number of minutes within
"Done when", and stopping early. Codex's `--approve-for-me` and
`--dangerously-bypass-hook-trust` only in temporary made-up repositories.

It stops and asks for: push, pull request, merge, tag, release; a path or a run beyond the
lists; an authority file; the user's own Codex or Claude settings.

## Risks And Recovery

- **It stops a healthy run.** The worst outcome of A, so silence alone never stops one, and
  Done 2 tests it. `--timeout` stays, and a revert of one commit removes the rest.
- **The measurement flatters splitting.** The rule and its limits are fixed above, the
  tests are hidden from the agents, and a tie means one agent.
- **Six small repairs are no large project.** The report says so. A long task is not
  measured here.

Not covered: a machine that loses power (the killed session comes close), a used-up quota
with the real message, macOS and Linux with real agents.

## Decisions

- 2026-12-31 (user): this small milestone instead of wave 4, with a plan first. Answer:
  "đồng ý, đẩy nhánh, merge rồi soạn plan đợt nhỏ đi". It allows this text, not yet the work.
- 2026-12-31 (auto): losing the connection before speed: it already costs up to half an hour.
- 2026-12-31 (auto): the host's own subagents for the measurement. No source read shows
  a gain from two vendors writing at the same time.

## Needs your input

- [x] 2026-12-31 — Q1 (Gate 1): this contract with its run limit. Options: (a) A and B;
  (b) A only, at most 6 Codex and 6 Claude sessions, USD 6; (c) no. Recommend (a): A repairs
  something seen, B answers whether several agents are faster here. Against: B
  costs most of the money and gives a tendency, not a proof. Blocks: everything.
  Answered 2026-12-31 (user): (a). "duyệt (a), làm plan steady-and-fas[t]".

## Progress

- [x] 2026-12-31: contract written after two runs that broke off and a search.
- [ ] Next: step 0, Codex questions this plan; then A1.
