# Execution Plan: a private friction log, off by default (roadmap AU29)

Date: 2026-12-28

## Status

Completed 2026-12-28 — PR #34 merged; Gate 1 passed 2026-12-28; solo mode.
Size: large (more than 10 files, most of them one or two lines). Risk: high
(authority wording changes, and a file that can hold secrets is involved).

## Outcome

- In a project that uses tientien-mode, nobody's failed commands or messages
  are written to a file that git commits.
- Nothing is logged unless the person at the machine turns the log on.
- A mistake made twice still leads to an offer to fix its cause, with no log.

## Context

- Authority: `SPEC.md` P7, P11 and section 4; `docs/spec/harness.md` R24,
  R36, R53; `docs/spec/hosts.md` R37, R39; `docs/spec/onboarding.md` R14.
- Settled (user, 2026-12-28, Q-M): private and off by default. It replaces
  Q3 (b) of 2026-12-22, which kept `friction.md` in git.
- Who writes the log today: the agent, told by `core/principles.md` and
  `playbooks/undo.md`; and `tt_hook.sh friction`, which only this repo
  registers (`.claude/settings.json`). The plugin's `hooks/hooks.json` does
  not have it, so for users this is mostly a change of text.

Measured 2026-12-28 on the merge of PR #33, scratch repositories, Windows:

| Case | Result |
|---|---|
| No `hooks` key, the done command fails with a home path and a fake token | both are in `friction.md`; `git add -A` stages it |
| The next session start | the same line, token included, goes into the session |
| `hooks: {friction: off}` in the personal file | no effect: the line is written, `tt_check.sh` warns |
| Ignore rule changed, log already committed | git still tracks it and shows the change |
| Log untracked in one clone, teammate pulls | the teammate's copy is deleted |
| Scaffold run on an older `.tientien/.gitignore` | kept as it is, no word about the log |

This repo's own log, on GitHub in a public repo: 25 lines besides the review
mark. 24 are `check failed`, 1 is a user correction, with their words quoted. One of the 24 is a false line. No
home path or token in it.

## Spec

| ID | Behavior |
|---|---|
| FL1 | The log is off unless `hooks: {friction: on}` stands in `.tientien/profile.local.yaml` (Q1). Off: the hook writes nothing and says nothing, session start does not show the log even if the file exists, and the agent does not write to it |
| FL2 | On: hook, session start and format work as today, and session start names `hooks.friction=on` among the personal settings, which is how the agent knows |
| FL3 | In the shared profile, `friction: on` has no effect and `tt_check.sh` says where it belongs; `friction: off` is accepted without a warning |
| FL4 | Setup ignores all of `.tientien/state/`. An older project's ignore file is not edited: the scaffold prints the line to remove |
| FL5 | `tt_check.sh` warns when git tracks the log. The warning gives the command that untracks it and says that a teammate's copy goes at their next pull |
| FL6 | The same mistake a second time in one task: the agent offers a fix, a check first, else one line for the project's own `AGENTS.md`, and shows it before writing. This needs no log |
| FL7 | Across sessions, only when the user asks to improve the harness: the transcripts are the source, plus the log if it is on. The reply says how far back they go |
| FL8 | "What next" and the inbox read friction lines only when the log is on. An undone decision is recorded by `overridden` on its line; the friction line is added only when the log is on |
| FL9 | The agent turns the log on only when the user asks, and checks first that git ignores the file |

Acceptance, by hand in a scratch repository and as tests:

1. Defaults, failing done command, then a correcting message: no file, no
   output, nothing for git to add.
2. The same with the personal switch on: the line is written, and
   `git status` does not list it.
3. A clone whose shared profile says `friction: on`: as 1, plus the warning.
4. An older project with a committed log: the check warns; no script edits
   or deletes anything.
5. No text under `skills/` tells the agent to write the log unconditionally.

Not here: masking secrets in a line (the log stays on the person's machine);
moving the hook into the plugin (R53); D30; changing `evals/ev1`, whose
fixture has a log but no check on it; the Stop hook (AU4).

## Plan

Principles check before design: P12 kept (FL9). R54 kept: `sh`, `awk`, `git`.
P7 and P11 change their wording, so Gate 1.

- `hooks/scripts/tt_hook.sh`: a small `friction_on`, which reads the personal
  file with the existing `personal` helper, replaces `hook_on friction` and
  guards the block in `session_state`; `personal_line` gains the key.
- `scripts/tt_check.sh`: the personal keys gain `hooks.friction`; FL3, FL5.
- `scripts/tt_scaffold.sh`, `scaffold/state.gitignore`: FL4.
- Text: `core/principles.md`, `core/triggers.md`, `playbooks/next.md`,
  `undo.md`, `harness-improvement.md`, `init.md`, `templates/friction.md`,
  `references/profile.md`, `adapters/hosts/claude-code.md` (transcripts are
  kept 30 days by default), `README.md`, `GLOSSARY.md`, `CHANGELOG.md`.

Patterns to follow: the personal switch and its tests
(`tests/test_personal_profile.py`), the note for an older setup
(`test_an_older_setup_gets_a_note_not_an_edit`), the tracked-file warning
(`test_the_check_warns_when_git_tracks_the_file`).

Proposed wording, for the Gate 1 yes:

- P7: "Plans, decisions, inbox, friction live in the repo" becomes "Plans,
  decisions and the inbox live in the repo".
- P11: "Friction is logged; a lesson becomes…" becomes "A lesson needs a
  mistake that really happened twice; it becomes…".
- Section 4, rule: "(logged in `friction.md`)" becomes "(quoted, with its
  date)". The open question on standalone skills loses "or logged in
  `friction.md`".
- R24, new first sentence: "The friction log, `.tientien/state/friction.md`,
  is private: git ignores it, and it is off until the person sets
  `hooks: {friction: on}` in the personal file (R37). Without it, a mistake
  made twice in one task gets an offered fix, and the transcripts are read
  when the user asks to improve the harness." The rest begins "When on:".
- R14: "plus friction lines not yet reviewed" gains "when the log is on".
- R36: the exceptions to turning a hook off in the profile gain "the
  friction log is off by default, R24".
- R37: the personal file may also set "the friction log".
- R39: "and logged as friction" gains "when the log is on".
- R53: "the same friction is logged in two or more projects" becomes "the
  same mistake is seen in two or more projects".

Principles check after design: no violation. No complexity table needed.

## Tasks

Tests come first in each task and are seen to fail.

- [x] T001 After Gate 1: SPEC wording, decision log entry.
- [x] T002 FL1, FL2: the hook. `tests/test_friction_hook.py`,
  `tests/test_session_state_hook.py`. Their fixtures turn the log on; new
  tests cover the default.
- [x] T003 FL3, FL5: `tt_check.sh`, `tests/test_tt_check.py`,
  `tests/test_personal_profile.py`.
- [x] T004 FL4: scaffold and ignore file, `tests/test_tt_scaffold.py`
  (`test_state_folder_ignored_but_friction_kept` flips, because the
  requirement does).
- [x] T005 FL6–FL9: the texts, with a test for acceptance 5; CHANGELOG,
  glossary.
- [x] T006 This repo, as Q2 says. Copy the log outside the repo first.
- [x] T007 Acceptance 1–5 by hand; `bash scripts/check.sh`; review by the
  `cap:review` and `cap:security-review` agents; fixes.

T003 needs T002 (the check and the hook must agree on what "on" means).

## Risks And Recovery

- Someone who relies on the log finds it silent after the update. The
  CHANGELOG gives the one line that turns it on; no file is deleted.
- Untracking the log deletes it in every other clone at the next pull, and
  here on a switch to a branch that still tracks it and back. It happened
  before with `halt-asks.log` (2026-12-22). Hence the copy in T006 and the
  sentence in FL5.
- What was already pushed stays in git history. Rewriting history is not
  proposed: this repo's log holds no secret.
- Mistakes across sessions are found only when the user asks, and only as far
  back as the host keeps transcripts: 30 days by default in Claude Code (its
  hooks page, read 2026-12-28).
- One commit per task; `git revert` is enough. No data to migrate.

## Unknowns

- Whether the agent really offers the fix at the second mistake (FL6): text
  only, `guess`. No eval scenario covers it.
- How long Codex keeps transcripts: not checked.

## Decisions

- 2026-12-28 (auto): a committed personal file may turn the log on, unlike
  the push guard's switch — it only writes a file on the person's own disk.
- 2026-12-28 (auto): changed after the review: `friction: on` counts only
  while git does not have the log and ignores it. A switch alone let an older
  project commit it, and a clone could bring its own log and switch.
- 2026-12-28 (auto): scripts warn about a tracked log and never untrack it —
  that would delete teammates' copies.

## Needs your input

- [x] 2026-12-28 — Q1: where is the log turned on? Options: (a) only in the
  personal file; (b) in the shared profile, for the whole team; (c) in
  either, the personal one wins. Recommend (a): the log is private, so its
  switch is too, and a cloned repo cannot start recording what someone types.
  Against: in a team, each person turns it on. Blocks: T002, T003.
  Answered 2026-12-28 (user): (a).
- [x] 2026-12-28 — Q2: this repo's own log, public on GitHub? Options: (a)
  untrack it, keep the file on this machine and turn it on in the personal
  file; (b) untrack it and leave it off; (c) leave it public. Recommend (a):
  the repo keeps testing its own feature, and quotes stop being published.
  Against: 24 of 25 lines are failed checks and one of them is false, so the
  log has shown little value; (b) is reasonable too. Blocks: T006.
  Answered 2026-12-28 (user): (a).
- [x] 2026-12-28 — Q3: the "Enforced by" cell of P11 in `SPEC.md` still names
  `friction.md`, now off by default. Options: (a) drop it, the playbook stays;
  (b) leave it. Recommend (a). Not in the approved wording. Blocks: nothing.
  Answered 2026-12-28 (user): (a).

## Progress

- [x] Current behavior measured and the plan written, 2026-12-28 (plan
  served by `ecc:plan`; specify and tasks by the fallbacks).
- [x] Gate 1, 2026-12-28 (user): the plan, the wording, Q1 (a), Q2 (a).
- [x] T001–T006, 2026-12-28 (implement served by `ecc:tdd-workflow`): 21 of
  252 tests red before the code; `bash scripts/check.sh` exit 0, 990 passed.
  This repo's log is untracked, kept on this machine with a copy beside it
  (`friction.backup.md`), and turned on in the personal file.
- [x] Acceptance 1–4 by hand in a scratch repository; 5 is a test.
- [x] T007, review by four agents (`ecc:code-reviewer`,
  `ecc:security-reviewer`, `ecc:silent-failure-hunter`,
  `ecc:pr-test-analyzer`; same model, fresh context;
  `ecc:python-reviewer` not started, the Python here is tests only and the
  last one read it). Fixed, 10 tests red first: an older project's log could
  still be committed; the new git call in `tt_check.sh` could start a program
  named by a cloned repo; a cloned log was shown in the session; a link was
  followed; an `on` without effect was silent; the inbox wrote a line with
  the log off; loose tests. Left open: D31 (older).
- [x] Round 2 of the security review, fix commit only: the four reproductions
  are gone, the push guard is not weaker in the cases tried. Two low points
  accepted: a copy without `.git` (a zip) that holds a committed log and
  personal file still shows that log at session start, as it shows the
  plans; no warning for a tracked log that is missing on disk (inferred).
- [x] First CI run of PR #34 red on macOS and Linux: `doctor.py` wants every
  path the skill names to exist, and a clean checkout has no
  `.tientien/state/` now. The state folder on this machine hid it. The two
  ignored paths are exempt; checked in a fresh clone.
- [x] PR #34 merged 2026-12-28; CI green on macOS, Linux and Windows, on the
  PR and on `main`.

## Result

FL1–FL9 shipped; CI on `main` is run 52328016186. Not measured: whether the
agent offers a fix at the second mistake (FL6, text only). Left open: D31,
and the two low points accepted in round 2 of the security review.
