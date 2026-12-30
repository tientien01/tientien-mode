# Execution Plan: equip Codex like Claude Code (H0B)

Date: 2026-12-30

## Status

Reviewed — Q1 and Q2 answered 2026-12-30, T001 built, Gate 1 still open. Piece H0B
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
| A rule with `decision="prompt"` matches `git push ...` and `gh pr create`. It misses `git -C x push`, `bash -lc "git add . && git push"` and `powershell -Command "git push"` (`codex execpolicy check`) | A rule can ask for the plain form. The guard has to stop the others. |
| Codex asks by itself before a command that needs the network in its default mode (documentation) | A second reason for a question, but it depends on the user's settings |

## Spec

| ID | Behavior |
|---|---|
| CP1 | Codex does not offer the fallbacks as skills (D33). The router still starts when named, and still reads the fallback files. |
| CP2 | One repository is a plugin for both hosts. The Codex manifest names its own hook file. The versions of all manifests agree. |
| CP3 | At session start in a project with `.tientien/`, Codex receives the same state text as Claude Code. Elsewhere it receives nothing. |
| CP4 | The actions the halt guard covers (push, pull request, merge, release, tag) end in a question to the user or a refusal, never in a silent run. See the table below. Other commands pass. |
| CP5 | The hooks start on Windows without `sh` on `PATH`, using the one that comes with Git. If none is found the reply says the guard is off. |
| CP6 | Codex skips plugin hooks until the user trusts them. The adapter says how, and the first reply on Codex says so when no session state arrived in a project that has it. |
| CP7 | A catalog candidate lists `codex` only after a live session offered and used it. First four: `ecc:intent-driven-development` (clarify), `ecc:tdd-workflow` (implement), `ecc:verification-loop` (verify), `ecc:benchmark-optimization-loop` (improve-metric). |
| CP8 | The generated role files start as Codex subagents. The adapter says that they share the parent's sandbox, so a strict read-only review uses `tt_run.sh`. |

CP4 in detail. "Plain" means one command that a shipped rule matches, with
no other command, wrapper, `~` or variable in the same call.

| Case | Guard | What the user sees |
|---|---|---|
| Plain form, rules installed, Codex can ask | lets it through | Codex's own approval prompt |
| Any other form | refuses, and names the plain form to use | The prompt, when the agent sends it again |
| Codex cannot ask (`bypassPermissions`, `dontAsk`) or the rules are missing | refuses | The command to run in their own terminal |
| The mode is missing from the event or unknown | refuses | As above |

The rules are one file of `prefix_rule` lines. The user adds it: the
playbook prints the text and where it goes. The guard looks for the file and
never writes it. Where an approval is given by Codex's automatic reviewer
instead of a person, the adapter says so, and check 6 records it.

Not here:

- the context budget hook. It reads the Claude Code transcript, and Codex
  says its transcript format may change;
- the friction hook, off by default (R24);
- a file or phrase that lets the agent approve its own push (P12);
- writing the user's Codex configuration or rules without a yes;
- choosing skills for a worker (H0C).

Acceptance. "Local" needs no model. "Live" is run by the user.

| # | Check | How |
|---|---|---|
| 1 | No fallback in the list of `codex debug prompt-input`. Every fallback folder carries the setting. | Local, plus a test for the files |
| 2 | Same version in every manifest. Every hook path exists. | Test |
| 3 | Each row of the CP4 table gives its answer. A refusal is `deny` with a reason. Claude Code still gets `ask`. | Test, for each action |
| 3b | Every plain form the guard lets through is matched by a shipped rule. | Test in the repository, and `codex execpolicy check` locally |
| 4 | An ordinary command, and text that only mentions a push, are not refused. | Test, existing cases reused |
| 5 | A new session names the open plan before the first task. | Live |
| 6 | In a throwaway repository with a local remote: a plain push shows a prompt, "no" leaves the remote unchanged, "yes" pushes. `git -C` and full access are refused. | Live, on Windows |
| 7 | With hooks not trusted, the reply says the guard is off. | Live |
| 8 | Each of the four skills is used once, seen in the event log. | Live |
| 9 | A role subagent finds a seeded defect and changes no file. | Live |

Proposed SPEC wording, for the Gate 1 yes:

- R26, added: "On a host whose hooks cannot ask, the guard refuses the command,
  always with the reason and the command for the user to run. A host that starts no
  hook, or waits for the user's trust, is reported as having no guard."
- R34, "the Codex copy turns off implicit invocation if Codex supports it
  (unverified, section 9)" becomes: "the Codex copy turns off implicit
  invocation for the router and for every fallback."
- Section 5.1, Codex row: "no hooks on this host" becomes "session state and
  halt guard through the plugin, after the user trusts them; no context
  budget". It stays **Partial** until the live checks pass.
- P5, "Enforced by": add that on Codex the guard refuses instead of asking.

If the user approves this text, CP4's table, the rules file, check 3b and check 6
shrink to one case: refused, with the command to run.

## Plan

Principles check before design: P5 and P12 kept (Codex becomes stricter and
the agent gains nothing). P2 and R40 kept (the script takes the answer as an
argument and names no host). R54 kept (`sh` only). P19 kept (host facts in
the adapter). R53: these hooks already serve in the plugin. This is a
second host, not a new hook.

- `skills/tientien-mode/fallbacks/*/agents/openai.yaml` (19 files), and a
  check in `scripts/doctor.py` that a new fallback has one.
- `.codex-plugin/plugin.json` and `hooks/codex-hooks.json`. The hook line
  passes `host-asks` to the guard. A separate file is safer than detecting the
  host: a wrong guess would let a push through.
- `hooks/scripts/tt_hook.sh`: `halt-guard [ask|host-asks]`, `ask` by default.
- `hooks/codex-halt.rules`: the rule lines the user installs.
- A Windows command (`commandWindows`) that finds `sh` from the folder of
  `git`.
- `adapters/hosts/codex.md`, `scripts/install.sh` (its output says "plugin or
  copy, not both"), README, `catalog/bricks.yaml`.
- `SPEC.md`, `docs/spec/`, `docs/decisions/log.md`, `CHANGELOG.md`, and the
  release list in `AGENTS.md` (one more manifest to bump).

Rejected:

- Rules only: they miss the forms above. An open issue reports a prompt rule
  ignored with full access (openai/codex 25312), another that a `~` in the
  command skips every rule (63384).
- Refusing every push: safe, but the user types each one. It stays the
  fallback when check 6 shows no prompt.
- One hook file with host detection: see above.

Principles check after design: no violation. The cost is 19 small files.

## Tasks

Tests first, seen to fail.

- [x] T001 CP1: the 19 files, the `doctor.py` check with a positive and a
  negative case. Close D33. Can ship alone.
- [ ] T002 After H0 and Gate 1: SPEC wording, decision log.
- [ ] T003 CP4: the guard's answers and the rule lines, with tests.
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
- The rules are experimental in Codex. The guard passes a plain push only
  because a prompt follows. If check 6 fails, refuse every push instead.
- The user picks "do not ask again" in the prompt. The strictest rule wins
  by the documentation. Check 6 tries it.
- A plugin update asks for trust again. Until then the guard is off. The
  adapter says so.
- One commit per task, `git revert` is enough. The user can turn the plugin
  off in Codex.

## Unknowns

- Which shell runs a hook on Windows, and whether `PLUGIN_ROOT` expands
  there. T004 probes it.
- Whether the ECC skills work well on Codex. Offered is not used.

## Needs your input

- [x] 2026-12-30 — Q1: on Codex a push is refused and you run it yourself.
  Accept? Options: (a) yes; (b) no guard on Codex, only the text rule.
  Recommend (a): with (b) nothing technical stops a push. Against: one more
  manual step for each push. Blocks: T003.
  Answered 2026-12-30 (user): neither. Use Codex's own prompt for the plain
  form and refuse the rest (CP4).
- [x] 2026-12-30 — Q2: start T001 now, before H0? Recommend yes: it fixes a
  defect, needs no SPEC change, and H0 would otherwise measure a list
  polluted by our own fallbacks. Against: H0 then has no "before" for this
  one point. It is already measured in the host plan. Blocks: T001.
  Answered 2026-12-30 (user): yes, on its own branch.
- [ ] 2026-12-30 — Gate 1: the SPEC wording above. It proposes to reverse the
  answer to Q1, on evidence read after it (2026-12-30):
  - two reports, on 0.135 and 0.158, of a `git push` that ran without a prompt
    under full access although a `prompt` rule matched
    ([25312](https://github.com/openai/codex/issues/25312), open; the second is one
    observation, not a reproduction);
  - the hook is told `permission_mode` but, by the
    [documentation](https://learn.chatgpt.com/docs/hooks), not the sandbox, so
    the guard cannot tell when letting the plain form through is safe (inferred);
  - `ask` from a hook is still not supported and the call goes on
    ([28437](https://github.com/openai/codex/issues/28437), open), and a `deny`
    without a reason goes on too ([68411](https://github.com/openai/codex/issues/68411)).

  Cost: the user runs each push themselves. Reopen when 28437 ships: then the
  guard asks, as on Claude Code. Blocks: T002 onward.

## Progress

- [x] 2026-12-30: spec written from the measurements above.
- [x] 2026-12-30: CP4 rewritten: the host's prompt plus a refusal.
- [x] 2026-12-30: T001 on `fix/d33-codex-fallbacks`. In a temporary copy
  `codex debug prompt-input` lists none of the 19. The router still starts
  when named and stays off otherwise ([runs](codex-acceptance.md#result)).
- [ ] Next: the arm with one candidate finishes H0. Then Gate 1 and
  T002.
