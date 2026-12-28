# Execution Plan: a profile with two required keys (roadmap AU25)

Date: 2026-12-28

## Status

Completed 2026-12-28 — merged in PR #29.
Size: large (10 or more files). Risk: medium (new logic in a check that
other scripts call; no guard or consent rule gets weaker).

## Outcome

- A project works with a profile of two lines, `done` and `authority`.
- A misspelt setting is named, with the likely right word, where the agent
  sees it, instead of being ignored under an `ok`.
- A project with no check command says so, and no report hides it.
- Every profile that passes today still passes.

## Context

- Authority: `SPEC.md` P6, P14, R5, R8, R35, R37, R48, R54; decision log
  2026-12-28. Roadmap row: [`improvement-roadmap.md`](../active/improvement-roadmap.md)
  wave 6, AU25.
- Next items build on this one: AU26 (what setup writes), AU27 (the
  `AGENTS.md` block, finding the check command), AU28 (personal file).

Measured 2026-12-28 at 21dab94, in scratch projects:

| Profile | `tt_check.sh` today |
|---|---|
| Only `done` and `authority` | Exit 1: no `schema`; missing `plans`, `language`, `bricks` |
| Five wrong names or values at once: `data_consnt`, `contex_window`, `role`, `mode: tema`, `explain_level: junor` | `ok`, exit 0, no word about them |
| `roles: {led: cluade}`, `stack: [pyton]`, `data_consent: [opena]` | `ok`, exit 0 |
| `done:` or `done: ""` | `ok`, exit 0, silent |
| The template's own `done: <one command …>` never filled in | `ok`, exit 0, silent |
| No `done` line | Exit 1, missing `done` |

- On the two-line profile, `tt_resolve.sh`, `gen_roles.sh`,
  `tt_uninstall.sh` (dry run) and the session-state hook already work:
  exit 0, with defaults. So the check asks for more than the scripts need.
- The template has 38 lines, 25 of them active.
- Gate 2 (`core/autonomy.md`) commits "only after the `done` command
  passes", and W1 evidence is "done command green". Neither says what holds
  when there is none.

Prior art (search summaries, 2026-12-28; sources not read in full):

- Cargo and pre-commit warn on an unknown key and go on
  ([Cargo discussion](https://internals.rust-lang.org/t/cargo-manifest-and-unused-manifest-key-allow-other-tools-to-extend-the-manifest/16333),
  [pre-commit test](https://sources.debian.org/src/pre-commit/4.5.1-1/tests/commands/validate_config_test.py)).
- Git suggests a command by edit distance with an empirical cut-off
  ([2008 patch](https://lore.kernel.org/git/20080828212722.GF6439@steel.home/)).
- Taken: warn, do not fail; suggest by edit distance. Not taken: acting on
  the guess. No dependency: a small `awk` function (R54).

## Spec

| ID | Behavior |
|---|---|
| PM1 | Required: `done` and `authority`. Any other key may be absent, `schema` included (absent means 1). `language` may hold one of its two keys |
| PM2 | One table, `references/profile.md`, lists every key: meaning, default, who reads it. A test holds the table and the check's key list equal |
| PM3 | The template is at most 10 lines: `done`, `authority`, a pointer to that table. Init adds a key only when its value differs from the default, so detected `bricks`, `stack` or a chat language are still written |
| PM4 | An unknown key gives `warning: profile: unknown key <x>; did you mean <y>?`, exit 0. Subkeys of `language`, `roles` and `templates` too. No suggestion when nothing is close |
| PM5 | The same for a value from a closed set: `mode`, `explain_level`, a `data_consent` provider, a role's runtime. `stack` is an open set: a warning only when the value is close to a known one. Chat language is free text: not checked |
| PM6 | `tt_resolve.sh` prints these warnings at the top of its stdout, so a later typo is seen at the next routed task and not only at setup |
| PM7 | An empty `done`, or the unfilled `<…>` placeholder, is legal: `note: no project check (done is empty)`, exit 0. A missing `done` line stays a problem |
| PM8 | With no project check, session start and "Done evidence" say `no project check`. What it means for a commit: Q1 |
| PM9 | `tt_scaffold.sh` adds the `done` line when it is absent, not only when it is empty (D24) |

A problem reported today stays a problem (exit 1): unknown hook, brick or
override name, a second model without consent. It gains the suggestion.

Acceptance:

1. The two-line profile passes `tt_check.sh`, and every script and hook
   that reads a profile runs on it.
2. Each misspelling in the table above gives one warning naming the right
   word, in the check and in the resolver.
3. The 0.7.0 template and this repo's profile pass with no warning.
4. `done:` empty gives the note in the check and one line at session start.
5. `data_consnt: [openai]` never counts as consent.

Not here: finding the check command (AU27), fewer files at setup (AU26),
the personal file (AU28), friction off by default (AU29), D23.

## Plan

- Principles check before design: R54 kept (`sh` and `awk`). R35 kept: a
  suggestion is text, never applied. P2, R40 kept: allowed providers and
  runtimes are read from the catalog, not written in the check. P14 kept.
  R37 and R8 change, so Gate 1.
- `scripts/tt_check.sh`: the required list drops to two; one key table; a
  `closest` function (edit distance at most 2, at most 1 for words up to
  five letters and for `stack`); a `warnings` subcommand that prints only the warnings.
  The `profile` subcommand's output does not change: five scripts parse it.
- `scripts/tt_resolve.sh`: prints the `warnings` output as `#` lines on
  stdout. Not stderr: D20 showed the agent misses it there.
- `hooks/scripts/tt_hook.sh`, `session_state`: one line when `done` is
  empty.
- `scripts/tt_scaffold.sh`: PM9.
- Text: `templates/profile.yaml`, new `references/profile.md`,
  `playbooks/init.md`, `core/autonomy.md`, `core/principles.md`,
  `references/work-types.md`, `README.md`, `GLOSSARY.md`. `SKILL.md` is at
  its 100-line limit: edit a line, add none.
- Proposed `SPEC.md` wording, for the Gate 1 yes:
  - R37: "**Profile, uninstall and upgrade**: only `done` and `authority`
    are required, and `done` may be empty; every other key has a documented
    default. An unknown key or value is a warning with the closest known
    word, never applied. The profile may carry a schema version (none means
    1); …" The rest is unchanged.
  - R8, added, if Q1 is (a): "A project whose `done` is empty has no
    project check: run what proves the task, commit, and say `no project
    check` in the report."
  - P6 and R48 stay; the W1 row says "done command green, or `no project
    check` stated and the task's own evidence run".
- Principles check after design: no violation. No complexity table needed.

## Tasks

Each task: a failing test, then the change, then one commit.

- [x] T001 After Gate 1: branch `feat/profile-minimal`; baseline
  `bash scripts/check.sh`; `SPEC.md` text and a decision log entry.
- [x] T002 PM1: `tt_check.sh`; a test that runs every profile reader on the
  two-line profile. `tests/test_tt_check.py`,
  `tests/test_profile_readers.py`.
- [x] T003 PM2, PM4, PM5: key table, suggestions, `references/profile.md`,
  the test that compares them (after T002). A false-suggestion test:
  unrelated words get none.
- [x] T004 PM6: `tt_resolve.sh`, `tests/test_tt_resolve.py` (after T003).
- [x] T005 PM7, PM8, PM9: check, hook, scaffold and the commit rule's text;
  their tests (after T002).
- [x] T006 PM3: template and `playbooks/init.md` (after T003, T005). The
  test that keeps this repo's profile in step with the template moves to
  the key table.
- [x] T007 README, glossary, CHANGELOG; close D24; note PV3, PV4, PV6 and
  the DS4 keys as Q2 decides; `bash scripts/check.sh`.
- [x] T008 Verify acceptance 1–5 by hand in scratch projects; review.

## Risks And Recovery

- A teammate on plugin 0.7.0 runs the old check on a new short profile: it
  says `missing plans`. The other scripts tested above still work. The
  CHANGELOG says to update together.
- A wrong suggestion misleads. It is only text, and nothing is edited.
- Fewer lines hide options. The template points to the table.
- "No project check" becomes an excuse to skip checking. The note repeats
  at every session start and in every report; AU27 then finds a command.
- One commit per task, so each can be reverted alone.

## Unknowns

- Whether agents repeat a resolver warning to the user: `guess`. Text only
  until AU39 allows an eval.
- BSD `awk` on macOS: known after CI (a push: HALT).

## Decisions

- 2026-12-28 (auto): warnings also go in the resolver — the check runs only
  at setup and plugin changes, the resolver at each routed task.
- 2026-12-28 (auto): no schema bump — no key is renamed or changes meaning.
- 2026-12-28 (auto): `project_terms` counts as known in the check — only
  this repo uses it (PV1), and a warning on each run would be noise.

- 2026-12-28 (auto): one commit for the feature instead of one per task —
  check, table, template and rule text are held together by the same tests.
- 2026-12-28 (auto): the limit is one edit up to five letters — with two,
  `note` was close to `mode` and `ruby` to `rust`.

## Needs your input

- [x] 2026-12-28 — Q1: `done` is empty; may the agent commit? Options: (a)
  yes, on a feature branch, after running what proves the task, and the
  report says `no project check`; (b) ask before each commit; (c) no commit
  until there is a command. Recommend (a): a docs or notebook repo may never
  have a command, and a commit on a branch can be undone. Against: a weaker
  gate than today's text. Blocks: T001, T005.
  Answered 2026-12-28 (user): (a).
- [x] 2026-12-28 — Q2: drop the planned keys `quick` (PV3), `private`
  (PV4), the rename of `tests` (PV6) and `runbooks`, `architecture`, `debt`
  (DS4)? Recommend yes: none is built, and each adds a line to learn. The
  DS4 paths stay as fixed defaults. Against: `private` was to name files the
  agent never reads; without it that rule is a sentence in `AGENTS.md`.
  Blocks: T007.
  Answered 2026-12-28 (user): yes, drop them.

## Progress

- [x] Current behavior measured and the plan written, 2026-12-28 (plan
  served by `ecc:plan`).
- [x] Gate 1, 2026-12-28 (user): plan, `SPEC.md` wording, Q1 (a), Q2 yes.
- [x] T001–T008, 2026-12-28 (implement served by `ecc:tdd-workflow`). Red:
  35 of 43 new tests failed before the change. Green: 781 passed, doctor and
  profile check ok. Acceptance 1–5 rerun on the scratch profiles of Context.
- [x] CI on Windows, macOS and Linux: green on PR #29 and on `main`,
  2026-12-28.

## Result

PM1–PM9 shipped: 781 tests passed, CI green on three systems. D24 closed.
Not measured: whether an agent repeats a resolver warning to the user
(waits for AU39).
