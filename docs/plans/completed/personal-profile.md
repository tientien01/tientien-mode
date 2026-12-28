# Execution Plan: a personal settings file (roadmap AU28)

Date: 2026-12-28

## Status

Completed 2026-12-28 — PR #32 merged; Gate 1 passed 2026-12-28; team mode.
Size: large (10 or more files). Risk: high (the push guard is a safety
check, and `docs/spec/` changes).

## Outcome

- A repository someone else wrote cannot switch off the question before a
  push, pull request, merge or tag. Only the person at the machine can.
- Each person sets their chat language, explain level and context limits
  without changing the team's file.
- A project without the personal file works as it does today.

## Context

- Authority: `SPEC.md` P5, P12; `docs/spec/harness.md` R26, R36, R54;
  `docs/spec/hosts.md` R37, R38. Roadmap row:
  [`improvement-roadmap.md`](../active/improvement-roadmap.md) wave 6, AU28.
- Settled earlier (user): the file name (2026-12-22), and that only this
  file may switch the push guard off (2026-12-27).
- Older, wider draft: PV2 in
  [`profile-v2.md`](../backlog/profile-v2.md). Its survey found the same
  split in BMAD (`config.toml`, `config.user.toml`) and Claude Code
  (`settings.json`, `settings.local.json`).

Measured 2026-12-28 at d28a4a8, scratch repositories, Windows, git 2.51:

| Case | Result |
|---|---|
| Profile without `hooks`, `git push` | the guard asks |
| Cloned repo whose committed profile has `halt_guard: off`, `git push` | silent |
| Session in a plain folder, `cd repo && git push` (D21) | silent |
| Session in a plain folder, `gh pr create -R a/b` (D21) | silent |
| `git ls-files` on a personal file that is untracked or ignored | exit 0, empty |
| The same, file committed and then cloned | names the file |
| The same, committed as `Profile.Local.yaml` or under `.TIENTIEN/` | names the file |
| The same, outside a git repo | exit 128 |

The clone rows shape the design: `.gitignore` does not stop anyone from
committing a file with the personal name, so the name alone proves nothing.
The guard has to ask git whether the file is tracked.

## Spec

| ID | Behavior |
|---|---|
| PL1 | `.tientien/profile.local.yaml` is optional, in the profile's format. It may hold `language.chat`, `explain_level`, `context_window`, `context_budget` and `hooks.halt_guard`. Its value wins over the profile's; a key it lacks comes from the profile, then the default |
| PL2 | `halt_guard: off` in the shared profile has no effect: the guard asks. `tt_check.sh` and `tt_resolve.sh` print a warning that names the personal file |
| PL3 | `halt_guard: off` in the personal file counts only when git answers that the file is not tracked. Tracked, no git repo, or a git error: the guard asks |
| PL4 | Any other key in the personal file has no effect and gives a warning, `done`, `authority`, `data_consent` and `bricks` included. A syntax slip there is reported by `tt_check.sh`; the guard then stays on |
| PL5 | Setup ignores the file in `.tientien/.gitignore`. In a project set up earlier, the scaffold prints a note with the line to add. `tt_check.sh` warns when the file is tracked |
| PL6 | Session start names the personal settings in effect in one line, so the agent uses them without a second read. No file, no line |
| PL7 | The agent writes the file only when the user asks, and adds the ignore line first. It never writes `halt_guard: off`: it prints the line for the user to paste |
| PL8 | Uninstall names the file in its dry run before the folder goes |
| PL9 | The guard also asks when the session's folder is not a git repo (closes D21) |

Acceptance, each by hand in a scratch repository and as a test:

1. A clone with `halt_guard: off` in its profile: `git push` asks.
2. The same clone with a committed personal file saying `off`: it asks,
   also when the file name has other capitals.
3. The user's own untracked personal file saying `off`: silent.
4. Personal `language: {chat: vi}` over a team `en`: the guard's question
   and the session line are Vietnamese and `vi`.
5. No personal file: the output of every script and hook is as before.
6. `git status` after setup and a personal file: the file is not listed.

Not here: `mode` (it has its own personal file), `roles`, the other hooks,
friction off by default (AU29), more commands for the guard (AU35), moving
this repo's own personal values out of its profile.

## Plan

Principles check before design: P5 gets stronger. P12 kept (PL7). R54 kept:
`sh`, `awk`, `git`. R35 kept: consent cannot be given in the personal file.
R26, R36 and R37 change, so Gate 1.

- `hooks/scripts/tt_hook.sh`: `profile_nested` takes the file to read; a
  small `setting` helper reads the personal file, then the profile, for the
  PL1 keys. `halt_guard` reads the switch from the personal file alone and,
  only when it says `off`, runs
  `git -c safe.bareRepository=explicit -C <root>/.tientien ls-files -- ':(icase)profile.local.yaml'`:
  exit 0 with empty output means personal. So the usual push costs no extra
  process. The option stops git from reading a repository hidden inside
  that folder. (Replaced after the review, see Decisions.)
- `scripts/tt_check.sh`: read the personal file with the same parser, check
  its keys and values, print the PL2, PL4 and PL5 warnings. The output of
  `profile` stays the shared file only: five scripts parse it, and none
  reads a personal key.
- `scripts/tt_scaffold.sh`, `scaffold/state.gitignore`,
  `scripts/tt_uninstall.sh`: PL5, PL8.
- Text: `references/profile.md` (which keys are personal), `SKILL.md` (at
  its 100-line limit: edit a line, add none), `playbooks/join.md` (one line
  that the option exists), `adapters/hosts/claude-code.md`, `README.md`,
  `GLOSSARY.md`, `CHANGELOG.md`.

Proposed wording, for the Gate 1 yes:

- R26, added: "The halt guard is switched off only in the person's own
  `.tientien/profile.local.yaml`, and only while git does not track that
  file; a committed file never switches it off."
- R26, if Q1 is (a): "except the halt guard, which runs in any git repo"
  becomes "except the halt guard, which runs in every folder".
- R36: "Each tientien-mode hook can be turned off on its own in the profile"
  gains "(the halt guard: only in the personal file, R26)".
- R37, added: "A personal file, `.tientien/profile.local.yaml`, never
  committed, may set the chat language, explain level, context limits and
  the halt guard; it wins over the profile for these and for nothing else."

Principles check after design: no violation. No complexity table needed.

## Tasks

Tests come first in each task and are seen to fail.

- [x] T001 After Gate 1: branch `feat/personal-profile`, baseline
  `bash scripts/check.sh`, `docs/spec/` wording, decision log entry.
- [x] T002 PL2, PL3 (and PL9 if Q1 is (a)): the guard.
  `tests/test_halt_guard_hook.py`, `tests/test_profile_readers.py`. The
  existing tests expect a shared `off` to silence the guard; they change
  because the requirement does, and each is named in the commit.
- [x] T003 PL1, PL6: the other hook settings and the session line (after
  T002, same file). `tests/test_context_budget_hook.py`,
  `tests/test_session_state_hook.py`.
- [x] T004 PL2, PL4, PL5: `tt_check.sh`, `tests/test_tt_check.py`.
- [x] T005 PL5, PL8: scaffold and uninstall, with their tests.
- [x] T006 PL7 and the texts, CHANGELOG, glossary; close D21 if Q1 is (a).
- [x] T007 Acceptance 1–6 by hand; `bash scripts/check.sh`; review by
  `ecc:security-reviewer` and the `cap:review` agents; fixes.

## Risks And Recovery

- Someone who has `halt_guard: off` in a profile today is asked again after
  the update. Intended; the warning and the CHANGELOG say where to move it.
- The personal file is ignored by git, so a new worktree or a second machine
  does not have it. The guard is then on, and the language falls back.
- Not covered: a personal file that arrives in an archive and is not
  tracked looks like the user's own. Nor can this plugin stop a repo's
  `.claude/settings.json` from switching hooks off; that is the host's
  trust question to the user. The adapter file says both.
- One commit per task, so each can be reverted alone. No data to migrate.

## Unknowns

- Folder and file names with other capitals on macOS: known after CI (a
  push: HALT).
- Whether agents follow the session line's language and explain level:
  `guess`, until AU39 allows an eval.

## Decisions

- 2026-12-28 (auto): narrower than PV2, without `mode` and `roles` — `mode`
  has a personal file, and a personal `roles` would hide a team change.
- 2026-12-28 (auto): `context_window` is personal beside `context_budget` —
  it follows the model each person runs, and one without the other gives a
  wrong warning.
- 2026-12-28 (auto): a tracked personal file still sets language and limits
  — harmless, and only the guard switch needs proof of who wrote it. The
  session line takes one short word as the language, so a committed file
  cannot put a sentence there.
- 2026-12-28 (auto): "tracked" is judged by comparing files, not names — two
  reviewers got past the name test with a clone that holds both `.TIENTIEN/a`
  and `.tientien/profile.local.yaml`, or `TIENTI~1/…` (reproduced, Windows).
  Git is asked from the folder that holds `.git`, so `safe.bareRepository`
  (git 2.38 and later) is not needed.
- 2026-12-28 (auto): one commit for the feature instead of one per task — the
  guard, the check and the changed tests hold each other.
- 2026-12-28 (auto): `tt_check.sh` asks the hook why an `off` has no effect
  and prints the reason — two separate judgments had disagreed.

## Needs your input

- [x] 2026-12-28 — Q1: fix D21 here too? A session opened in a folder that is
  not a git repo is not asked before `cd repo && git push` or
  `gh pr create -R`. Options: (a) yes, the guard asks in every folder; (b)
  no, leave it open. Recommend (a): same function and same requirement, and
  the change removes a condition. Against: people who open a session in a
  plain folder see a question they do not see today. Blocks: PL9 only.
  Answered 2026-12-28 (user): (a).

## Progress

- [x] Current behavior measured and the plan written, 2026-12-28 (plan
  served by `ecc:plan`).
- [x] Gate 1, 2026-12-28 (user): plan, wording, Q1 (a).
- [x] T001–T007, 2026-12-28, team mode. Tests by a separate Test-author who
  did not read the scripts: 37 of 51 red before the code. Four reviewers
  (`ecc:code-reviewer`, `ecc:security-reviewer`,
  `ecc:silent-failure-hunter`, `ecc:pr-test-analyzer`; same model, fresh
  context) found two ways past the guard and nine smaller points; fixed,
  with regression tests by the Test-author. Round 2 of the security review:
  no finding.
- [x] Ubuntu 22.04 (git 2.34, `dash`): 411 passed, 1 skipped, in the five
  test files of the hook and the personal file.
- [x] PR #32 merged 2026-12-28; CI green on macOS, Linux and Windows, on the
  PR and on `main`.

## Result

PL1–PL9 shipped; CI on `main` is run 52296503098. D21 closed. A committed
file no longer switches the push guard off. Not measured: whether agents
follow the session line's language and explain level (after AU39). Not
covered: a personal file that arrives untracked in an archive, and a repo's
own `.claude/settings.json` (Risks).
