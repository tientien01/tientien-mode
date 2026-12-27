# Execution Plan: bug fixes from the 2026-12-27 audit

Date: 2026-12-27

## Status

Active — the user approved the plan 2026-12-27; fixes run in task order. Bugs only: the
rest of the audit is waves 6–8 of
[`improvement-roadmap.md`](improvement-roadmap.md). Size: large by file
count. Risk: high (AF3 and AF4 change the push guard).

## Outcome

- A setting is never dropped in silence: the check names the line.
- The push guard asks for ordinary ways of writing a command it already
  lists, and looks at the branch the command runs on.
- Setup, a clone and an uninstall leave the project's files right.
- An unmapped skill in `overrides` obeys the same rules as a mapped one.

## Context

- Source: 17 read-only audit agents run 2026-12-27 (7 on the SPEC, 9 on
  the product, each group ending in a skeptic). Their reports were in a
  temporary folder; what this plan needs is copied here.
- "Rerun" below means the Lead reproduced it on 2026-12-27 at 5741461.
  "Reported" means an audit agent measured it and the Lead did not rerun
  it: reproduce it first, and drop the item if it does not reproduce.
- Authority: `SPEC.md` P5, P12, R10, R15, R18, R26, R35, R37, R54.
- Pre-existing and separate: D19 in [`known-defects.md`](known-defects.md).

## Spec

| ID | Wrong today | Evidence | Right |
|---|---|---|---|
| AF1 | A syntax slip after the first valid key drops every later setting; `tt_check.sh` prints `ok` | Rerun: a stray line above `roles: {reviewer: codex}` with empty `data_consent` gives `ok`, exit 0; without the line, exit 1. Cause: `load_profile` looks for the error mark only at the start of the output. The existing tests plant every error before a valid key | Exit 2 with the line number, wherever the slip is. A valid block list at column 0 is read |
| AF2 | The hook and the check read the profile differently | Reported: `hooks: {halt_guard: off}` and `language: {chat: vi}` pass the check and the hook ignores them; `context_window: 0` divides by zero; a misspelt `state/mode` is read two ways | Both readers give the same value for both forms; 0 is refused; an unknown mode counts as unset |
| AF3 | The guard is silent for ordinary shapes of commands it lists | Rerun: `timeout 60 git push`, `if true; then git push; fi`. Reported: loops, `xargs`, `git --git-dir … push`, a continued line, a push after a comment holding an apostrophe | It asks. Commit messages, heredocs, `echo` and `grep` stay silent |
| AF4 | The guard reads the branch of the project folder, not of the folder the command runs in | Rerun: from `feat`, `git checkout main && git merge feat` is silent; on `main`, `git merge feat` asks. Reported: worktrees both ways; profile not found from a subfolder; `default_branch` ignored | It uses the event's `cwd`, follows a branch switch in the same command, falls back to `default_branch`, and finds the profile upward |
| AF5 | A `CLAUDE.md` linked to `AGENTS.md` loses the rules | Rerun with a hard link: after the scaffold the block holds only `@AGENTS.md`; the user's text survives. Reported: same with a symlink; a second import is added when one exists | A linked or already importing `CLAUDE.md` is left alone and reported |
| AF6 | A correct setup fails after a clone | Rerun: `path not found` for the plans and decisions folders, exit 1, because git keeps no empty folder. Reported: init writes no `state/mode`, so the person who ran it is later greeted as a new teammate | A missing plans or decisions folder is a note, exit 0; init writes `state/mode` |
| AF7 | The `AGENTS.md` block orders agents to start a skill they cannot see | `SKILL.md` has `disable-model-invocation: true`; reported: 3 of 3 ev13 plugin replies said the skill was not available | The line tells the user's command, and does not ask the agent to start it |
| AF8 | `overrides` skips the rules on candidates | Rerun: `review: "codex:codex-rescue"` with empty `data_consent` gives `ok`; `[a, b]` gives `ok` and resolves to `[a`; one override hides ECC's four reviewers. Reported: a winner is printed without its phase's fallback file; Claude Code install lines are printed on Codex | Consent and second-model rules apply; a list is refused with a clear message; every winner shows its fallback file; install lines only when asked |
| AF9 | Uninstall leaves files without saying so | Reported: generated `tt-*` role files stay and point at the deleted profile; 7–8 scaffold files stay and only `README.md` is named | Generated role files are removed; everything that stays is listed |
| AF10 | A user is probably asked for permission each time the skill runs its own scripts | `SKILL.md` has no `allowed-tools`; the prompt itself is inferred | The resolver and the check run without a prompt; no other script does |

Not in this plan: adding commands the guard does not list today (other
forges, `npm publish`, `gh pr review`), the personal file, any new
feature, removing the `disable-model-invocation` flag.

## Plan

- Principles check: R54 kept (POSIX `sh`, BSD tools and Git Bash). P12:
  AF10 grants a permission, so it needed the user's yes (given, see
  Decisions) and covers two read-only scripts by name. R18, R35: AF8
  brings the code in line with them; no SPEC change. R26: AF4 stays
  inside a git repo the command runs in.
- AF3 design: skip shell keywords, wrapper commands with their options
  and durations, and comments; join continued lines. An early exit for
  commands with no guarded word also saves time on every shell command,
  but only after quotes, backslashes and line joins are removed: without
  that, `git pu""sh` asks today and would go silent (measured by the
  audit). Every guarded word is tested against the filter.
- Known limits to state, not fix: `sudo -u <user>`, PowerShell indirection
  such as `iex`, scripts, git aliases and connector (MCP) tools.
- The user decided that a committed profile may not switch the guard off.
  That needs the personal file, so it is AU28 in the roadmap. Until then a
  cloned repo can still silence the guard (rerun: `halt_guard: off`).

## Tasks

Each task: a test that fails today, then the fix, then one commit.

- [x] T001 AF1: `scripts/tt_check.sh`; `tests/test_tt_check.py`.
- [x] T002 AF2: `tt_hook.sh`, `tt_check.sh`, `tt_resolve.sh` (after T001).
- [x] T003 AF3: `tt_hook.sh`; `tests/test_halt_guard_hook.py`, asking and
  silent cases, and the time for `ls` before and after.
- [x] T004 AF4: `tt_hook.sh`; branch, worktree and subfolder cases (after
  T003).
- [x] T005 AF5: `scripts/tt_scaffold.sh`; link and import fixtures, applied
  twice.
- [x] T006 AF6: `tt_check.sh`, `playbooks/init.md`; clone fixture (after
  T001).
- [x] T007 AF7: `scaffold/AGENTS.block.md` and this repo's `AGENTS.md`; a
  test that the block orders no start while the flag is set.
- [x] T008 AF8: `tt_resolve.sh`, `tt_check.sh`; resolver tests (after T001).
- [x] T009 AF9: `scripts/tt_uninstall.sh`; round trip leaves only listed
  files.
- [ ] T010 AF10: `SKILL.md`; read the host's current docs for the form,
  then one interactive run by the user.
- [ ] T011 CHANGELOG; `bash scripts/check.sh`; second look at the guard
  diff (high risk).

## Risks And Recovery

- The guard may start asking too often. Silent cases are tested beside
  the asking ones; a false prompt costs one click, a miss costs a push.
- AF1 makes some profiles fail that passed before. That is the point: the
  message names the line, and nothing is edited for the user.
- Each fix is its own commit, so one can be reverted alone.

## Unknowns

- macOS and Linux behaviour before CI runs (CI needs a push: HALT).
- Closed 2026-12-28: the host does prompt for our scripts (AF10). Measured
  with `claude -p` 2.1.355 in scratch projects: a script with no
  `allowed-tools` rule "requires approval"; with the rules both scripts run,
  and another script, `&&` with another script and `$(...)` are still
  stopped. The interactive run by the user is still open (T010).

## Decisions

- 2026-12-27 (user): the resolver and the profile check may run without a
  permission prompt; no other script (AF10).
- 2026-12-27 (user): a repo's committed profile may not switch off the
  push guard; only a personal file may (AU28 in the roadmap).
- 2026-12-27 (auto): bugs get their own plan and later waves go to the
  roadmap, so one plan is open at a time and there is one order of work.

## Needs your input

Nothing blocks these fixes. Questions for later waves are in the roadmap.

## Progress

- [x] Audit done and the plan written, 2026-12-27.
- [ ] Next: the user's go, then T001.

## Validation

- Focused proof: the test named in each task, failing before and passing
  after.
- End-to-end proof: scaffold a scratch repo, clone it, check it, uninstall
  it; feed the guard hook JSON only, never run an outward command.
- Done command: `bash scripts/check.sh`.
