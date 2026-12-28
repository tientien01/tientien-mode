# Execution Plan: bug fixes from the 2026-12-27 audit

Date: 2026-12-27

## Status

Completed 2026-12-28: AF1–AF10 merged in PR #27 (fa34a33), CI green;
the guard review that was due before the merge ran after it, on
`chore/release-0.7.0`. Bugs only: the rest of the audit is waves 6–8 of
[`improvement-roadmap.md`](../active/improvement-roadmap.md). Size: large by file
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
- Pre-existing and separate: D19 in [`known-defects.md`](../active/known-defects.md).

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
- Known limits to state, not fix: PowerShell indirection such as `iex`,
  scripts, git aliases and connector (MCP) tools; text piped or passed to a
  shell (`echo … | sh`, `ssh`, `find -exec`, a heredoc into `bash`); a
  redirect written before the command (`>log git push`); a branch switch
  that fails (`git checkout x || git merge y`). The redirect left this list
  with the review after the merge. `sudo -u <user>` was on this
  list and is covered: the option table AF3 needed handles it.
- The user decided that a committed profile may not switch the guard off.
  That needs the personal file, so it is AU28 in the roadmap. Until then a
  cloned repo can still silence the guard (rerun: `halt_guard: off`).

## Tasks

Each task: a test that fails today, then the fix, then one commit.

- [x] T001 AF1 (77a4370): `scripts/tt_check.sh`; `tests/test_tt_check.py`.
- [x] T002 AF2 (a2c883f): `tt_hook.sh`, `tt_check.sh`, `tt_resolve.sh` (after T001).
- [x] T003 AF3 (cf764d7): `tt_hook.sh`; `tests/test_halt_guard_hook.py`, asking and
  silent cases, and the time for `ls` before and after.
- [x] T004 AF4 (788b4fe, a3191d1): `tt_hook.sh`; branch, worktree and subfolder cases (after
  T003).
- [x] T005 AF5 (3c6bed4): `scripts/tt_scaffold.sh`; link and import fixtures, applied
  twice.
- [x] T006 AF6 (f4caf7b): `tt_check.sh`, `playbooks/init.md`; clone fixture (after
  T001).
- [x] T007 AF7 (db043fe): `scaffold/AGENTS.block.md` and this repo's `AGENTS.md`; a
  test that the block orders no start while the flag is set.
- [x] T008 AF8 (c2456d2): `tt_resolve.sh`, `tt_check.sh`; resolver tests (after T001).
- [x] T009 AF9 (367d8f8): `scripts/tt_uninstall.sh`; round trip leaves only listed
  files.
- [x] T010 AF10 (c6bcdcb, 971ce74): `SKILL.md`; read the host's current docs for the form,
  then one interactive run by the user.
- [x] T011 (the commit that ticks this line) CHANGELOG; `bash scripts/check.sh`; second look at the guard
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
  stopped. The user's first interactive run (2026-12-28) still prompted:
  the agent wrote the path with backslashes and the rule has forward ones.
  My probes had missed it, since the model used there changed the slashes
  itself. Fixed in 971ce74, checked with the user's model (k = 1).

## Decisions

- 2026-12-27 (user): the resolver and the profile check may run without a
  permission prompt; no other script (AF10).
- 2026-12-27 (user): a repo's committed profile may not switch off the
  push guard; only a personal file may (AU28 in the roadmap).
- 2026-12-27 (auto): bugs get their own plan and later waves go to the
  roadmap, so one plan is open at a time and there is one order of work.

- 2026-12-28 (auto): the session's project decides which profile the guard
  obeys; the profile of a repo the agent enters counts only when the project
  is no git repo (AF4). Otherwise a cloned repo could switch the guard off.
- 2026-12-28 (auto): an override that runs a second model stays `start: user`
  with consent too, and the next candidate is named beside it (AF8, R18).

## Needs your input

- [x] 2026-12-28 — AF10: does a prompt appear for `tt_resolve.sh` or
  `tt_check.sh` in an interactive run (`claude --plugin-dir .
  --permission-mode default`)? Answered 2026-12-28 (user): no, at 971ce74
  in the terminal on 2.1.358. A run from the VS Code chat did not count: it
  loaded the installed 0.6.0.

## Progress

- [x] Audit done and the plan written, 2026-12-27.
- [x] All ten reproduced, then fixed test first, 2026-12-28. No item was
  dropped. AF7: the flag was checked, the three ev13 replies were not.
- [x] Second look at the guard diff by the same agent: 3,872 random
  commands, old guard against new (JSON only), plus a dash and POSIX awk
  run. It found two holes the AF4 fix had opened, closed in a3191d1. No
  independent review (solo).
- [x] The user's interactive run (T010): no prompt, 2026-12-28.
- [x] Push, PR #27, merge and CI on macOS, Linux and Windows, 2026-12-28.
- [x] Independent review of the guard, after the merge instead of before
  it: four read-only reviewers (same model, fresh context), 2026-12-28.
  Findings and fixes in Result.

## Result

- AF1–AF10 are fixed and on `main` (PR #27, CI green).
- The late review found no command the merge had made silent. It found
  older holes and gaps in the new branch tracking; those with a
  reproduction got a failing test first, then the fix:
  - PowerShell text was read by Bash rules: a here-string or block comment
    with an apostrophe, a backtick escape, a path ending in a backslash,
    git by its full path and `$x = git push` hid the push.
  - Bash: `$'…'`, `<<<`, `((x << 2))` and an unbalanced parenthesis or
    quote in a heredoc inside `$(…)` hid what followed.
  - `git checkout main > /dev/null && git merge x`, a PowerShell path to a
    worktree and a visit to another repo lost the branch.
  - A 150 KB command took 24 s against the host's 10 s limit; now 0.8 s
    (one run each, Windows).
- Old hook against new on 1,490 random commands: the same answer in all;
  400 of them the same under `gawk --posix`.
- A second round read only the fix and found five rare shapes the fix
  itself had made silent; each has a test and is fixed. That last change was
  not reviewed again (two rounds at most); tests and the comparison cover it.
- 9 of 12 deliberate breaks of the hook had passed the tests unseen; each
  now has a case.
- Left open: D21–D25 in [`known-defects.md`](../active/known-defects.md),
  and the limits in the comment above `halt_kind()`.
- `git subtree push` was never listed and is still not asked.
- No second-vendor review.

## Validation

- Focused proof: the test named in each task, failing before and passing
  after.
- End-to-end proof: scaffold a scratch repo, clone it, check it, uninstall
  it; feed the guard hook JSON only, never run an outward command.
- Done command: `bash scripts/check.sh`.
