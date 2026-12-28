# Execution Plan: an isolated eval runner (roadmap AU39)

Date: 2026-12-28

## Status

Completed 2026-12-28 — PR #33 merged; Gate 1 passed 2026-12-28; solo mode.
Size: medium (9 files besides plans). Risk: high (it changes how reported
numbers are made). `SPEC.md` does not change.

## Outcome

- An eval run does not depend on the connectors, model or memory of the
  person whose machine runs it.
- Each result row says what it measured: commit, model, Claude Code version.
- "The agent did not test" and "the agent did not call `check.sh`" are two
  results, not one.

## Context

- Roadmap: [`improvement-roadmap.md`](../active/improvement-roadmap.md) wave 8, AU39;
  order and "no eval before it" answered by the user (Q-U, 2026-12-28).
- Code: `evals/run.sh`, `scripts/evals.py`, `tests/test_evals.py`. Five
  scenarios use `ran_after_last_edit`: ev2, ev3, ev7, ev8, ev14.
- Why our own runner: [prior art 4.6](../../research/prior-art.md). That
  still holds: no other tool read there reruns the done command here.

Measured 2026-12-28, Windows. "Old runs" are the 167 transcripts still on
this machine (2026-12-21 to 2026-12-23).

| Question | Result |
|---|---|
| Were personal connectors loaded in old runs? | Yes, in all 167: 43 to 194 MCP tools, ten different model, version and count mixes. Some servers were still `pending` at the start, so the count changed between runs of one arm |
| Which model? | `claude-opus-5-5` in all 167, by default only. The default here is `claude-opus-5-6` now |
| Which Claude Code? | 2.1.351 and 2.1.355; now 2.1.358 |
| `--strict-mcp-config`, 2.1.358 | 167 tools become 30, MCP servers 6 become 0; with `--plugin-dir` ECC also 0 |
| `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` | the session's memory folder is gone from the start event |
| `--model` with a full name | the start event reports that name |
| PowerShell | offered to the agent in every run, never in `--allowedTools`. In the 2026-12-22 rerun, 4 of the 12 ev2 and ev3 runs without the typed command had every test after the last edit denied |
| `bash check.sh`, `time sh check.sh` | the check says "did not run" (wrong) |
| `sh check.sh` that was denied | the check says "ran" (wrong): it never reads the call's result |

The last two rows are defects in the grader that the roadmap did not list.

## Spec

| ID | Behavior |
|---|---|
| ER1 | Every arm runs with `--strict-mcp-config` and auto memory off |
| ER2 | The model is always passed by full name: `EVAL_MODEL`, else one default written in `run.sh` (Q1) |
| ER3 | `PowerShell` joins `--allowedTools` |
| ER4 | Each row holds what the session reported at its start: `model`, `cli` (Claude Code version), `mcp_servers` (count), `tools` (count), `plugins` (name and version), and from the checkout `commit`, `dirty`, `changes` (a hash of what is uncommitted) and the plugin's `version` |
| ER5 | A run is not graded, and the loop stops with exit 3 and says why, when its start event is missing or incomplete, shows an MCP server, or shows another model, version or set of plugins than asked; or when it ended without a result or with an API error |
| ER6 | `ran_after_last_edit` is replaced by two checks. `proof_after_last_edit`: after the last edit, a command that tests the change ran, by the scenario's list (`check.sh`, `python -m unittest`). `done_command_after_last_edit`: the profile's command itself ran |
| ER7 | A call counts as run only when it has a result and the host did not mark it as refused (`permission_denials`, `non_execution_kind`); its words are never read for this. A red test run counts as run: whether the code is right is `command_passes` |
| ER8 | The usual ways to start the command all count (`bash`, `sh`, a path, `time`, `timeout`, `uv run`, `bash -c`); naming it does not (`cat`, a commit message, any quoted text). A write after the run in the same call is an edit |
| ER9 | `done_command_after_last_edit` is reported and not scored: `"scored": false`, left out of `score` and `passed`, shown as its own column in the summary |
| ER10 | The summary never pools rows that differ in commit, uncommitted changes, model, Claude Code version or ECC version: each mix has its own line. A row from before this plan shows `-` |
| ER11 | A folder that has rows takes no other setup: exit 2 on resume, and also when the checkout changes while the loop runs |

Why ER9: a bare agent has no reason to read `.tientien/profile.yaml`, the
only place in the fixtures that names `check.sh` as the command. Scoring it
would give the plugin arms a point for a rule the other arm never saw.

Acceptance:

1. A fake `claude` that prints a start event with one MCP server, with
   another model, or with none: exit 3, no row written (ER5).
2. The arguments the fake `claude` receives hold ER1–ER3 in every arm.
3. A row from a clean and from a changed checkout: `dirty` false and true.
4. Old transcripts graded again, before and after: every changed verdict is
   listed and explained by ER6–ER8, none by chance.
5. A real smoke run, ev2 with a0 and a1s, k = 1: 0 MCP servers, the asked
   model, no PowerShell denial, all ER4 fields filled.

Not here: new scenarios and the block-only arm (AU40), a baseline over all
scenarios (AU40, cost question Q-S), the effort level, running arms at the
same time, evals on macOS or Linux.

## Plan

Principles check before design: P14 and P15 get stronger (a number names its
setup). R54 kept: dev tooling only, nothing under `skills/`, no new
dependency.

- `evals/run.sh`: the flags of ER1–ER3 in the one place that builds the
  arguments (lines 55–57); memory off beside the existing `unset` block. The
  setup (commit, dirty, model, version) is written once to
  `$OUT/setup.json` and compared on resume.
- `scripts/evals.py`: `read_transcript` also returns the start event and
  keeps each result under its call's id, so a check can ask "was it denied".
  A new `verify-run` command does ER5, so `run.sh` holds no JSON parsing.
  The two checks share one helper; `_invokes` gains ER8.
- `evals/ev{2,3,7,8,14}/checks.json`: the two checks in place of the old one.
- `GLOSSARY.md`: only if a new term stays in the docs.

Patterns to follow: a check kind has one positive and one negative proof
(`tests/test_evals.py:172`); an unknown kind stops loudly
(`scripts/evals.py:294`); the runner is tested with a fake `claude`
(`tests/test_evals.py:404`).

Principles check after design: no violation. No complexity table needed.

## Tasks

Tests come first in each task and are seen to fail.

- [x] T001 After Gate 1: baseline. Grade the old transcripts whose repo
  folder still exists with today's grader; keep the output outside the repo.
- [x] T002 ER6–ER9: the two checks and the score; `checks.json` of the five
  scenarios.
- [x] T003 ER4, ER5: start event, row fields, `verify-run`.
- [x] T004 ER1–ER3, ER11: `run.sh` with the fake `claude` tests.
- [x] T005 ER10: summary.
- [x] T006 Acceptance 4: grade the T001 set again, list each change.
- [x] T007 Acceptance 5: the smoke run (about USD 0.50, `guess`; hard cap
  USD 2), both arms at the same time in separate `EVAL_OUT` folders.
- [x] T008 `bash scripts/check.sh`; review by the `cap:review` agents; note
  in the roadmap that numbers before this commit do not compare.

T002 comes before T003 (same file). T004 needs T003.

## Risks And Recovery

- Old and new numbers do not compare. Intended; ER10 keeps them apart, and
  the old rows stay in `evals/results/` unchanged.
- A later Claude Code may load something else from the user's account. ER5
  stops on MCP servers only; `tools` in each row shows any other change.
- Isolation also removes what real users have: with their connectors on, a
  session starts with more tokens. The evals compare arms; they do not
  predict one user's bill.
- PowerShell allowed means more commands run unasked. The `claude` process
  already has Bash unasked in the same throwaway repo, so the reach is the
  same.
- One commit per task; `git revert` is enough. No data to migrate.

## Unknowns

- Whether a denial always reads the same in the transcript. The result event
  lists `permission_denials`; T002 uses that list first, the text second.
- User-level hooks are off by `--setting-sources project` (inferred from the
  old runs' plugin list, not tested alone).

## Decisions

- 2026-12-28 (auto): ER9, the done command is reported and not scored — the
  bare arm never sees that rule. Open to the user's veto at Gate 1.
- 2026-12-28 (auto): the two grader defects (ER7, ER8) are fixed here — same
  function, and splitting the check without them keeps wrong numbers.
- 2026-12-28 (auto): one commit for the code instead of one per task — the
  grader, the runner and the scenario files hold each other.
- 2026-12-28 (auto): refusals are read from the host's own marks, not from
  words — in 169 transcripts the marks named every refused call (measured).
- 2026-12-28 (auto): `git` errors stop the grading — a repo without `.git`
  passed every "unchanged" check.
- 2026-12-28 (auto): a contaminated run stops the loop instead of being
  marked — a marked row can still be averaged by mistake.

## Needs your input

- [x] 2026-12-28 — Q1: which model is the default? Options: (a)
  `claude-opus-5-6`, today's default on this machine; (b)
  `claude-opus-5-5`, the model of every old run; (c) a cheaper model.
  Recommend (a): it is what the user works with, and (b) would not make old
  numbers comparable, because the tools and checks change too. Against: a
  strong model leaves less room to show a gain, which AU40 has to live with.
  Blocks: T004, T007.
  Answered 2026-12-28 (user): (a).

## Progress

- [x] Current behavior measured and the plan written, 2026-12-28 (plan
  served by `ecc:plan`). Probes cost USD 0.36.
- [x] Gate 1, 2026-12-28 (user): the plan, Q1 (a).
- [x] T001–T005, 2026-12-28 (implement served by `ecc:tdd-workflow`): 42 of
  74 tests red before the code; commit 3a1d2cd.
- [x] T006: 155 old runs graded again; 51 use the replaced check. 41 keep
  their verdict. 9 ran `python -m unittest` after the last edit (proof yes,
  done command no) and 1 ran `bash check.sh`. No other check changed.
- [x] T007: ev2, k = 1: a0 and a1s on 3a1d2cd (USD 0.31), then a0, a1s and
  a1-ggoff on 649d962 (USD 0.54). In all five: 0 MCP servers, the asked
  model, the asked plugins, no refusal, every ER4 field filled. The a1-ggoff
  run tested without calling `check.sh`: the case ER6 separates. It shows that the runner works,
  not what the plugin is worth.
- [x] T008, review by four agents (`ecc:python-reviewer`,
  `ecc:code-reviewer`, `ecc:silent-failure-hunter`, `ecc:pr-test-analyzer`;
  same model, fresh context). Fixed, 45 tests red first: a cut transcript was
  graded; the checkout could change under a running loop; a plugin that did
  not load kept its arm's name; quoted text counted as a run; an empty commit
  or a login error made a normal row; weak tests. Round 2 (fix diff only):
  no high finding, two narrow ones fixed (a write under `/tmp`, a run inside
  `"$(…)"`). Not changed: two start
  events in one transcript (never seen).
- [x] PR #33 merged 2026-12-28; CI green on macOS, Linux and Windows, on the
  PR and on `main`.

## Result

ER1–ER11 shipped; CI on `main` is run 52312412691. An eval run no longer
loads the user's connectors or memory, and each row names its commit, model
and versions. Numbers from before 3a1d2cd do not compare with later ones. Not
measured: what the plugin is worth (AU40, waits for Q-S); evals on macOS or
Linux.
