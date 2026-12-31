# Milestone contract: a lost connection costs minutes, and splitting work is measured

Date: 2026-12-31

## Status

Completed 2026-12-31 (pull request 44, merge 5b69e4f). Gate 1 passed the same day (Q1 a). Two medium plans, one approval. Risk: medium for
A (the launcher), high for B (reported numbers). It follows the
[two hosts work](two-hosts-2.md); the terms are defined there. Written by one
agent and questioned by Codex ([step 0](#step-0-results)).

## Outcome

When the connection or a session dies in the middle, the user loses minutes, not half an
hour, and not the reasons behind a decision. When the user wants something fast, the agent
knows from a number whether splitting it helps.

**Non-goals:** two hosts writing at once, sub-leads, messages between agents, a skill index
(each keeps its trigger in [wave 4](two-hosts-2.md#wave-4--count-then-decide));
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
  from silence alone: a long test is silent too. Then the plan stops and asks. For Claude the output becomes a
  stream, if A1 shows that this makes the difference visible.
- **A3, what it says.** "connection lost", exit 4, tried again after 5 minutes and not after an
  hour. Files inside the card's scope stay, and the next run may go on from them, as today
  after a failed check.
- **A4, reasons first.** Before the first write the plan holds each thing the user said with
  its reason, in the user's words. Then the two killed sessions are repeated.

Files: `S/scripts/tt_run.sh`, `tests/test_tt_run.py`, `S/adapters/second-model/`,
`S/fallbacks/session/FALLBACK.md`, `S/core/autonomy.md`, `S/templates/plan.md`,
`S/references/agents.md` (it says "an hour" today).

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

  Two runs each show a tendency only. The rule says so. It is read per host and per kind of
  work, and says nothing where nothing was run. In `solo` no subagent writes (R18): there
  the agent suggests `team`.
- **How it is counted** (step 0). The first result the Lead calls done is frozen, and the
  hidden tests run on it once; a run that stops early counts as not done. Time is from start
  to that result, waiting included; cost covers the subagents. Both ways start from the same
  commit, in alternating order. Model and effort are read from the logs; where they differ or
  cannot be read, the pair decides nothing. Reported numbers are high risk, so Codex
  reviews B too.

Files: `S/references/agents.md`, `S/adapters/hosts/`, `evals/`, `docs/research/prior-art.md`.

### Both

Tests first, each seen red. After each plan: `tt_guard.sh` against its file list, one
independent review, the done command, a commit. At most two review-fix rounds. Also changed:
`CHANGELOG.md`, `GLOSSARY.md`, `AGENTS.md` (the line on current plans), `docs/plans/`,
`docs/decisions/log.md`, `docs/milestones/`.

**Runs:** at most 14 Codex and 14 Claude sessions; subagents count with their Lead. A Claude
session is capped at USD 1, those of B at USD 2: at most USD 22, as the CLI counts it.
At the limit the rest is reported as not run.

## Step 0 results

Codex, read-only, 12 findings. Eleven hold, one by half, and the text above and the design
below carry them. None changes a choice of the user. Heaviest: a lowered time limit would
have stopped the silent check of Done 2; a retry line must not count as progress; a file that
quotes the message must not stop a run; tests that decide "done" cannot count defects
afterwards. Half: the launcher already compares the files after every kind of stop; a
test now says so for this one.

## A1 results

2026-12-31, Codex 0.180.0 and Claude Code 2.1.358, native Windows, through a local proxy
that goes silent and refuses new connections. One run each, made-up files.

| | Codex | Claude, `stream-json` |
|---|---|---|
| Longest silence while healthy | 75 s, a `sleep 75` | 4 s |
| First word after the cut | 302 s: `ERROR: Reconnecting... 2/5` | 181 s: event `api_retry`, `error_status` null |
| Then | The same line again after 9, 17, 30 and 53 s, "waiting for network" | Silent; it announces a wait of 599 s |
| No network from the start | Ends by itself with 1 after 22 s | `api_retry` again and again; goes on when the network is back |

So both name the loss. Design: for Codex the line has to come again after 15 s or more with
nothing else between, since a quoted line comes once and a reconnected run stops repeating
it. For Claude the event cannot be quoted, as text is escaped there; after it nothing may
move for 120 s. A changed wording in a later version leaves the time limit, as today.

## Plan A results

2026-12-31, native Windows, made-up repositories, one run each.

| Run | Seen |
|---|---|
| Codex builds, network silent and new connections hang | Stopped 358 s and, with a lower limit, 354 s after the cut; "connection lost", exit 4, two files kept. Codex says nothing for 317 s, then a line every 15 s. The final limit replayed with these times stops at the second line, about 340 s (inferred) |
| Claude builds, the same | Stopped 310 s after the cut, files kept. The end was exit 1, by a mistake of the test bench (a glob opened too early); exit 4 is tested with a stand-in only |
| Codex runs a check that is silent for 485 s | Not stopped; "result: done". Exit 3 from the rights of the test folder (D56) |
| Network back after four tries, then 65 s of silence (replay) | Not stopped |
| Claude leads and is killed after 1 min, Codex goes on | Ten of ten facts with their reasons; work finished, 15 tests green |
| Codex leads and is killed after 1 to 2 min, Claude goes on | Ten of ten; work finished, 12 tests green. The state was rebuilt from Codex's log, since the test folder shut out its files |

Codex's review of A: ten findings, nine hold and are fixed, one was met by a stricter
check without proof that it can happen. The heaviest: a cut-off answer could count, and a
time limit written `08` left no limit at all. No second round: the fixes are covered by
tests that were red before, except the race at the end of a run.

## Plan B results

2026-12-31. Table, limits and reading: [prior art 4.18](../../research/prior-art.md#418-one-agent-against-three-measured-here).
On six separate repairs three subagents were as fast as one agent, on the coupled change about
70 % slower, at 1.9 to 3.1 times the cost. So one agent stays the default for small work
(`S/references/agents.md`).

Different from the plan: Codex ran out of credits in its second pair, so it has one pair, and
could not review B; another Claude model did (ten findings, all on the wording, worked in).
Six runs went at once in each batch, not in alternating order. The adapters needed no change.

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
- [x] 2026-12-31, step 0 and A1 (results above). Sessions used: 3 of 14 on Codex, 2 of 14 on
  Claude.
- [x] 2026-12-31, plan A (results above). `bash scripts/check.sh`: 1415 passed, 4 skipped.
  Sessions used: 9 of 14 on Codex, 6 of 14 on Claude.
- [x] 2026-12-31, plan B (results above) and
  [report 005](../../milestones/005-mat-mang-va-chia-viec.md). Sessions used: 13 of 14 on Codex,
  14 of 14 on Claude, about USD 7.2 where a cost was reported (two killed sessions had none).
- [x] 2026-12-31: pushed and merged with [own-skills](own-skills.md) in pull request 44 on the
  user's word; CI green on all three systems.

## Result

Merged 2026-12-31 as pull request 44 (5b69e4f), released in 0.9.0. A lost connection ends a run
within about 6 minutes, keeps the files and is tried again after 5 minutes (D55). A session killed in
the middle was resumed by the other host with ten of ten facts, both ways. Small work stays with
one agent, by the table in [prior art 4.18](../../research/prior-art.md#418-one-agent-against-three-measured-here).
The report is [005](../../milestones/005-mat-mang-va-chia-viec.md).

Limits: one live run per case, on Windows; exit 4 for Claude is tested with a stand-in only; Codex
has one pair of the measurement, not two; a long task was not measured.

Follow-up: D56, found here, stays in the [register](../active/known-defects.md).
