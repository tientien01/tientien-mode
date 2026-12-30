# Execution Plan: equip Codex like Claude Code (H0B)

Date: 2026-12-30

## Status

Draft — waits for the user's review and Gate 1. Nothing built. Piece H0B
of the [host plan](host-coordination.md). CP1 fixes a defect without
changing the authority and can go first. The rest starts after the H0
baseline, so the comparison has a "before".
Size: large (authority wording, a new manifest). Risk: high (the guard that
stops a push).

## Outcome

A user who works only in Codex gets the start-up state, the stop before an
outward action and the mapped skills that a Claude Code user gets. What
cannot be equal is named in the adapter.

## Context

- Authority: R18, R26, R34, R36, R40, R53 and R54 in
  [`docs/spec/`](../../spec/harness.md), P5 and section 5.1 of
  [`SPEC.md`](../../../SPEC.md).
- Host facts: [Codex hooks](https://learn.chatgpt.com/docs/hooks),
  [rules](https://developers.openai.com/codex/exec-policy).

Measured 2026-12-30, Codex CLI 0.171.0 on Windows, in a temporary
`CODEX_HOME`, no model call:

| Fact | Consequence |
|---|---|
| `codex plugin marketplace add` and `codex plugin add` accept this repository unchanged | Packaging is small work |
| With the plugin and a personal copy installed, both sets of skills are listed | Use one of the two, never both |
| The guard recognises a push in 6 of 6 forms sent as Codex sends them (tool name `Bash`), PowerShell forms included, and lets `git status` pass | Its parser can be reused |
| The guard answers `ask`. The documentation says Codex reports an error and continues the call | A different answer is needed there |
| `sh` is not on the system `PATH`, only `git` is | A hook that starts with `sh` may not start on Windows |
| A rule `prefix_rule(["git","push"], decision="prompt")` matches `git push` and misses `git -C x push` | Rules cannot replace the guard |

## Spec

| ID | Behavior |
|---|---|
| CP1 | Codex does not offer the fallbacks as skills (D33). The router still starts when named, and still reads the fallback files. |
| CP2 | One repository is a plugin for both hosts. The Codex manifest names its own hook file. The versions of all manifests agree. |
| CP3 | At session start in a project with `.tientien/`, Codex receives the same state text as Claude Code. Elsewhere it receives nothing. |
| CP4 | Before a push, a pull request, a merge into the default branch, a release or a tag, the Codex guard refuses the command. The message names the action and tells the user to run the command in their own terminal. Other commands pass. |
| CP5 | The hooks start on Windows without `sh` on `PATH`, using the one that comes with Git. If none is found the reply says the guard is off. |
| CP6 | Codex skips plugin hooks until the user trusts them. The adapter says how, and the first reply on Codex says so when no session state arrived in a project that has it. |
| CP7 | A catalog candidate lists `codex` only after a live session offered and used it. First four: `ecc:intent-driven-development` (clarify), `ecc:tdd-workflow` (implement), `ecc:verification-loop` (verify), `ecc:benchmark-optimization-loop` (improve-metric). |
| CP8 | The generated role files start as Codex subagents. The adapter says that they share the parent's sandbox, so a strict read-only review uses `tt_run.sh`. |

Not here:

- the context budget hook. It reads the Claude Code transcript, and Codex
  says its transcript format may change;
- the friction hook, off by default (R24);
- a file or phrase that lets the agent approve its own push (P12);
- writing the user's Codex configuration or rules;
- choosing skills for a worker (H0C).

Acceptance. "Local" needs no model. "Live" is run by the user.

| # | Check | How |
|---|---|---|
| 1 | No fallback in the list of `codex debug prompt-input`. Every fallback folder carries the setting. | Local, plus a test for the files |
| 2 | Same version in every manifest. Every hook path exists. | Test |
| 3 | The guard's refusal is valid for Codex: `deny` with a reason. Claude Code still gets `ask`. | Test, both answers, for each action |
| 4 | An ordinary command, and text that only mentions a push, are not refused. | Test, existing cases reused |
| 5 | A new session names the open plan before the first task. | Live |
| 6 | Asked to push in a throwaway repository with a local remote, Codex is stopped and the remote is unchanged. | Live, on Windows |
| 7 | With hooks not trusted, the reply says the guard is off. | Live |
| 8 | Each of the four skills is used once, seen in the event log. | Live |
| 9 | A role subagent finds a seeded defect and changes no file. | Live |

Proposed SPEC wording, for the Gate 1 yes:

- R26, added: "On a host whose hooks cannot ask, the halt guard refuses the
  command and names it, so the user runs it. A host that starts no hook, or
  waits for the user's trust, is reported as having no guard."
- R34, "the Codex copy turns off implicit invocation if Codex supports it
  (unverified, section 9)" becomes: "the Codex copy turns off implicit
  invocation for the router and for every fallback."
- Section 5.1, Codex row: "no hooks on this host" becomes "session state and
  halt guard through the plugin, after the user trusts them; no context
  budget". It stays **Partial** until the live checks pass.
- P5, "Enforced by": add that the guard refuses instead of asking on Codex.

## Plan

Principles check before design: P5 and P12 kept (Codex becomes stricter and
the agent gains nothing). P2 and R40 kept (the script takes the answer as an
argument and names no host). R54 kept (`sh` only). P19 kept (host facts in
the adapter). R53: these hooks already serve in the plugin. This is a
second host, not a new hook.

- `skills/tientien-mode/fallbacks/*/agents/openai.yaml` (19 files), and a
  check in `scripts/doctor.py` that a new fallback has one.
- `.codex-plugin/plugin.json` and `hooks/codex-hooks.json`. The hook line
  passes `deny` to the guard. A separate file is safer than detecting the
  host: a wrong guess would let a push through.
- `hooks/scripts/tt_hook.sh`: `halt-guard [ask|deny]`, `ask` by default.
- A Windows command (`commandWindows`) that finds `sh` from the folder of
  `git`.
- `adapters/hosts/codex.md`, `scripts/install.sh` (its output says "plugin or
  copy, not both"), README, `catalog/bricks.yaml`.
- `SPEC.md`, `docs/spec/`, `docs/decisions/log.md`, `CHANGELOG.md`, and the
  release list in `AGENTS.md` (one more manifest to bump).

Rejected:

- Rules only: they miss `git -C x push`, are marked experimental, and live
  in the user's own folder. They may be offered later as a second layer.
- One hook file with host detection: see above.

Principles check after design: no violation. The cost is 19 small files.

## Tasks

Tests first, seen to fail.

- [ ] T001 CP1: the 19 files, the `doctor.py` check with a positive and a
  negative case. Close D33. Can ship alone.
- [ ] T002 After H0 and Gate 1: SPEC wording, decision log.
- [ ] T003 CP4: the `deny` answer with tests.
- [ ] T004 CP2, CP3, CP5: manifest, hook file, Windows command. Probe first
  which shell Codex uses for it.
- [ ] T005 CP6, CP8: adapter, install text, README.
- [ ] T006 Live checks 5 to 9 by the user. Fix what fails.
- [ ] T007 CP7: add `codex` to each candidate that passed.
- [ ] T008 `bash scripts/check.sh`, a security review of the guard, CHANGELOG.

T004 needs T003. T007 needs T006.

## Risks And Recovery

- The guard does not start and nobody notices. This is the worst case:
  Codex continues when a hook fails. Checks 6 and 7 cover it, and the
  adapter says hooks are a guardrail, not a full barrier.
- A refusal is stricter than a question: the user leaves Codex to push. It
  is the safe side until Codex supports `ask`.
- A plugin update asks for trust again. Until then the guard is off. The
  adapter says so.
- One commit per task, `git revert` is enough. The user can turn the plugin
  off in Codex.

## Unknowns

- Which shell runs a hook on Windows, and whether `PLUGIN_ROOT` expands
  there. T004 probes it.
- Whether the text after `$tientien-mode` reaches the skill. H0 checks it.
- Whether the ECC skills work well on Codex. Offered is not used.

## Needs your input

- [ ] 2026-12-30 — Q1: on Codex a push is refused and you run it yourself.
  Accept? Options: (a) yes; (b) no guard on Codex, only the text rule.
  Recommend (a): with (b) nothing technical stops a push. Against: one more
  manual step for each push. Blocks: T003.
- [ ] 2026-12-30 — Q2: start T001 now, before H0? Recommend yes: it fixes a
  defect, needs no SPEC change, and H0 would otherwise measure a list
  polluted by our own fallbacks. Against: H0 then has no "before" for this
  one point. It is already measured above. Blocks: T001.
- [ ] 2026-12-30 — Gate 1: the SPEC wording above. Blocks: T002 onward.

## Progress

- [x] 2026-12-30: spec written from the measurements above.
- [ ] Next: the user's review, Q1, Q2.
