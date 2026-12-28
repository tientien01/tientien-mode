# Execution Plan: daily rules in the AGENTS.md block (roadmap AU27)

Date: 2026-12-28

## Status

Completed 2026-12-28 — merged in PR #31.
Size: large (10 or more files, most of them text). Risk: medium (new logic
in a script that writes users' files): one independent review of the diff.

## Outcome

- An agent that only reads `AGENTS.md`, with no command typed, knows this
  project's check command, its tool rules and when to stop for the user.
- Setup finds the check command the project already uses, in any language,
  and says where it found it.
- The block stays at 15 lines or fewer.

## Context

- Authority: `SPEC.md` P1, P4, P13, P14; R5, R8, R15, R16, R37. Roadmap:
  [`improvement-roadmap.md`](../active/improvement-roadmap.md) wave 6. User decision
  Q-T, 2026-12-28: work still starts by the typed command; the daily rules
  go in the block; the effect is measured after AU39.
- Builds on AU25 (an empty `done` is legal) and AU26 (three files).

Today, at 1074430:

| Case | Today | Label |
|---|---|---|
| Finding the command | `playbooks/init.md` step 1: `scripts/check.sh`, a Makefile `check:` target, then one test command per language. Docs, CI, `justfile`, `tox.ini` and other runners are not named; Java has a stack value but no command | read |
| `tooling: ["Use pnpm; never npm"]` in the profile | Not in the block; only an agent running the skill reads it | measured |
| `["Use pnpm, never npm"]`, a comma inside quotes | Read as two broken items; `tt_check.sh` prints no error for the list | measured |
| `done: make check # from ci.yml` | The command is read without the comment; `tt_check.sh` ok | measured |
| `done: ruff check . && mypy src && pytest -q` | Works in the profile and the block | measured |
| Project's own `AGENTS.md` says "commit straight to trunk" | The block says the opposite and not which one wins | measured |
| Push, PR, merge | The block says nothing; the push guard asks only where the plugin is installed | read |

Prior art, read 2026-12-28:

- [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) (abstract):
  context files do not generally raise the success rate and add over 20 %
  cost; their instructions are followed; repository overviews do not help;
  they are useful for non-standard practices. So: few lines, only what the
  agent cannot guess, no overview.
- Codex `/init` (openai/codex `8eb11e4`,
  `codex-rs/tui/assets/prompt_for_init_command.md`): a 200–400 word guide with
  project structure and style. Not taken: longer, and mostly overview.
- [agents.md](https://agents.md/): build and test commands and testing
  instructions are what it suggests to cover.

## Spec

| ID | Behavior |
|---|---|
| AB1 | The block's rules, in the draft below. Every line is a rule or a path; no overview |
| AB2 | "Rules outside this block win over it": the project's own text decides a conflict (P4) |
| AB3 | The profile's `tooling` items appear on one `Tools:` line; no `tooling`, no line |
| AB4 | Init looks for the check command by reading, in this order: (1) one the project's docs name (`AGENTS.md`, `CLAUDE.md`, contributing guide, README); (2) a script or runner target that lints and tests; (3) the lint and test steps CI runs on a pull request, joined with `&&`. A name with no script or target behind it is skipped. Never taken: steps that install, deploy, publish or need a secret |
| AB5 | The setup line shows the source, `done make check (from CONTRIBUTING.md)`, and the profile keeps it as a comment after the value. When CI checks more than the chosen command, the line says what is left out |
| AB6 | After the yes, init runs the command once. It starts: kept, and a red result is reported as red. It cannot start here (a tool or dependency is missing): `done` stays empty, and the report names the command and what is missing |
| AB7 | The tool rule comes from a lock file (`pnpm-lock.yaml`, `yarn.lock`, `bun.lock`, `uv.lock`, `poetry.lock`) or from the docs, is shown in the setup line, and is written to `tooling` |
| AB8 | A comma inside quotes stays inside its item, in `tt_check.sh` and in every script or hook that reads the profile |
| AB9 | A profile value holding a TIENTIEN marker is refused before anything is written (closes D27) |

Draft of the block, full size, 15 lines:

```markdown
<!-- TIENTIEN:BEGIN -->
## Working with coding agents (tientien-mode)

- Rules outside this block win over it.
- Done command: `make check`. Run it before every commit; show its result lines.
- It fails or did not run: say `not done` and why.
- Tools: Use pnpm; never npm.
- Authority: `SPEC.md`, `AGENTS.md`. These win; report a conflict, never resolve it.
- Plans: `docs/plans/active`. Decisions: `docs/decisions`.
- Commit only on a feature branch, one logical step each.
- Ask the user before a push, pull request, merge, tag or deploy.
- Never read `.env*` or credentials.
- The user starts the working mode by typing `/tientien-mode <task>`; agents
  cannot start it: without it, follow the lines above.
<!-- TIENTIEN:END -->
```

With no check command, its two lines become one: `Done command: none yet; run
what proves the change and say "no project check" in reports.`

Acceptance, in scratch projects:

1. Docs name `make check`, CI runs more: the setup line names the command,
   its source and what CI adds.
2. Only CI knows the commands: `done` is its lint and test steps; its
   install and deploy steps are not in it.
3. A language with no row today (a `justfile`, Java with Gradle): found.
4. The docs name a target that no longer exists: skipped, and said.
5. Nothing found: `done` stays empty; nothing is invented.
6. A second `--apply` changes nothing, a block written by 0.7.0 is refreshed
   in place, and text outside the markers is byte for byte the same.

Not here: the personal profile (AU28), the friction default (AU29), looking
for installed skills (AU32), measuring the effect (after AU39).

## Plan

- Principles check before design: P1 kept (still one "ok?"); P2 kept (runner
  names are examples, no host named); P12 kept (the block adds stops, no
  freedom); R54 kept (`sh`, `awk`). R15 changes, so Gate 1.
- Finding the command stays with the agent, as text in `playbooks/init.md`.
  A script would have to parse CI files and prose in POSIX `sh`, and would
  again be one template per tool.
- Rendering stays in `scripts/tt_scaffold.sh`: AB3, AB9. The parser fix
  (AB8) is in `tt_check.sh`; other readers are found and checked first.
- Text: `scaffold/AGENTS.block.md`, `playbooks/init.md`, `adopt.md`,
  `references/profile.md`, `README.md`, `CHANGELOG.md`, this repo's block.
- Proposed `SPEC.md` wording (`docs/spec/onboarding.md`), for the Gate 1 yes:
  - R15, added to the `AGENTS.md` bullet: "It carries the daily rules for an
    agent that has not started the mode: the check command and the project's
    tool rules as detected, when to ask the user, what not to read. Rules
    outside the block win over it."
  - R15, new bullet: "The check command is the one the project already uses,
    found in its docs, a runner or CI, and shown with its source. It is
    `inferred` until it has run here, then `measured`. None found: `done`
    stays empty."
  - Q2's answer adds one sentence to that bullet.
- Principles check after design: no violation. No complexity table needed.

## Tasks

Each code task: a failing test first, then the change.

- [x] T001 After Gate 1: `SPEC.md` text and a decision log entry in one commit.
- [x] T002 AB8: list every reader of profile lists, then fix the comma.
  `tests/test_profile_minimal.py` or the parser's own test file.
- [x] T003 AB1–AB3, AB9: block and `tt_scaffold.sh` (after T002).
  `tests/test_tt_scaffold.py`; D27 leaves `known-defects.md`.
- [x] T004 AB4–AB7: `playbooks/init.md`, `adopt.md`, `references/profile.md`.
- [x] T005 README, CHANGELOG, this repo's own block; `bash scripts/check.sh`.
- [x] T006 Acceptance 1–6 by hand; one independent review of the diff.

## Risks And Recovery

- The block costs every session about four more lines. Kept at 15 by the
  test; the paper above is why it may not grow.
- AB4 is text: whether an agent follows the order is `inferred` until AU39
  allows an eval. T006 only shows that the text is enough for one agent.
- CI steps may assume Linux or a service. AB6 runs the command once, so this
  shows at setup and not at the first commit.
- An old project keeps its old block until `tt_scaffold.sh --apply` runs
  again; both versions stay valid.
- Each task can be reverted alone.

## Unknowns

- Whether the daily rules improve results at all: not known; measured after
  AU39 (the "block only" arm of AU40).

## Decisions

- 2026-12-28 (auto): the source of the command is a comment in the profile,
  not a new key or a block line — it already parses, and an agent at work does
  not need it.
- 2026-12-28 (auto): AB8 and D27 are fixed here — this plan is the first to
  print `tooling`, so both would now reach a user's `AGENTS.md`.

- 2026-12-28 (auto): the line endings and the missing last newline outside the
  block are kept at a refresh (acceptance 6, R15) — found by the Test-author;
  after AU27 every older project refreshes its block.
- 2026-12-28 (auto): a command that cannot start here stays as a comment after
  the empty `done` — the trial setup lost it otherwise; `playbooks/join.md`
  offers it to a teammate who has the tool.
- 2026-12-28 (auto): from the review (one agent, same model, fresh context):
  `tooling` that is no list is a problem. Older and rare, not fixed here: D28,
  D29.

## Needs your input

- [x] 2026-12-28 — Q1: may the block tell every agent to ask before a push,
  pull request, merge, tag or deploy? Options: (a) yes; (b) no, only the push
  guard and the typed command ask. Recommend (a): without the plugin nothing
  asks today. Against: in a team whose agents open pull requests on their own
  they would stop, until the team writes its own rule outside the block.
  Blocks: T003. Answered 2026-12-28 (user): (a).
- [x] 2026-12-28 — Q2: a check command was found but cannot start on this
  machine. Options: (a) leave `done` empty, say which command and what is
  missing; (b) write it anyway, marked "not run yet". Recommend (a): with (b)
  no commit is allowed until the tool is installed, for a command nobody saw
  work here. Against: a teammate whose machine has the tool gets no check
  until someone runs setup's step again. Blocks: T004.
  Answered 2026-12-28 (user): (a).

## Progress

- [x] Current behavior measured and the plan written, 2026-12-28 (plan
  served by `ecc:plan`).
- [x] Gate 1, 2026-12-28 (user): the plan, the `SPEC.md` wording, Q1 (a),
  Q2 (a). Team mode for this plan.

- [x] T002–T006, 2026-12-28 (implement served by `ecc:tdd-workflow`, team
  mode, tests by a separate Test-author). Red: 27 of 143 tests in three files
  failed on the old code. Acceptance 1–5: a fresh agent followed
  `playbooks/init.md` in five scratch projects and named the expected command
  or none in each; four could not start here (no `make`, `just`, `pnpm`), a
  sixth project covered a command that runs. Acceptance 6: tests.
- [x] PR #31 merged 2026-12-28; CI green on the PR and on `main`.

## Validation

- Focused: `uv run pytest tests/test_tt_scaffold.py`.
- End to end: acceptance 1–6. Done command: `bash scripts/check.sh`.
- macOS and Linux: CI after a push (HALT).

## Result

AB1–AB9 shipped: 820 tests on Windows; CI green on three systems (runs
52255234953, 52256047270). D27 closed; D28 and D29 opened. Not measured:
whether the block changes how agents work (AU40, "block only").
