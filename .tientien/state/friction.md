# Friction log

Raw evidence for tientien-mode self-improvement (`playbooks/harness-improvement.md`).
Append one line per signal; never edit past lines. The signal field is one
kind from this list (session start counts unreviewed lines per kind):
`user corrected the agent` (a correction, a revert, an auto decision
overridden), `check failed` (a check or gate), `wrong approach`,
`tool failed`, `hook denied`, `output too large`, `over budget` (turns,
tokens, time, or a bounded loop at its limit), `no route fit`,
`ask gate missed` (a question that should have passed the ask gate).
Anything else counts as `other`. (A declined suggestion goes to
`declined.md` beside this file: `core/triggers.md`.) An inbox review appends
`- YYYY-MM-DD | reviewed | lines above | inbox`; lines after the last one are
unreviewed. A failing done command is appended by the project's friction
hook when it is on.

Format: `- YYYY-MM-DD | signal | evidence (file, commit, quote) | suspected rule`
— the rule as a SPEC ID (`R8`, `P14`) or a file path (`core/autonomy.md`),
`-` when unknown: the session start lists each one named twice.
- 2026-12-18 | user corrected the agent | "ý của tôi là bạn hãy tạo 1 file duy nhất, giảng bài chi tiết… bằng tiếng việt" after LEARNING-PLAN.md was written as an English outline | SKILL.md first reply (intent check skipped for a W6 doc); core/principles.md Friction (not logged at the time)
- 2026-12-18 | check failed | first LEARNING-PLAN.md draft named a session-start text from another plugin and a non-existent gen_roles dry mode; second draft had SKILL.md at 92 lines (97) and a wrong Codex step list; found by running the commands | fallbacks/document/SKILL.md step 4 (check against the code before reporting)
- 2026-12-18 | check failed | gateguard denied 1 of 2 parallel README.md edits; the other was applied (half-applied batch) | catalog/bricks.yaml ecc notes (first-touch writes one file per call)
- 2026-12-19 | check failed | gateguard denied 6 first-touch edits in parallel batches (decisions/log.md, SPEC.md, v0.5-evals-backlog.md ×2, friction.md, plus two new plan files); in one batch the second SPEC.md edit applied while the first was denied (half-applied authority edit), fixed by a retry | catalog/bricks.yaml ecc notes; v0.5-evals-backlog.md Q1; roadmap AU17
- 2026-12-19 | check failed | gateguard asked for facts before the first Bash call, the new halt-guard.md and the first improvement-roadmap.md edit of the session (3 retries, no batch half-applied this time since edits were sent one file at a time) | catalog/bricks.yaml ecc notes; v0.5-evals-backlog.md Q1
- 2026-12-19 | check failed | gateguard denied the first edit of a 2-edit tt_check.sh batch while the second applied (half-applied again), and a 3-edit tt_hook.sh batch; 11 fact-gate denials this session | catalog/bricks.yaml
- 2026-12-21 | check failed | gateguard: 7 fact-gate denials this session (first Bash, 3 "destructive" scratchpad setups incl. `git checkout --` in a throwaway repo, first edits of a test, tt_hook.sh, settings.json, plan); a 2-edit tt_hook.sh batch was denied whole (nothing applied this time) | catalog/bricks.yaml
- 2026-12-21 | check failed | `bash scripts/check.sh` exit 1: exit=1 / Found 6 errors. | -
- 2026-12-22 | reviewed | lines above | inbox
- 2026-12-22 | check failed | `bash scripts/check.sh` exit 1: exit=1 / Found 1 error. | -
- 2026-12-22 | check failed | `bash scripts/check.sh` exit 1: exit=1 / Found 2 errors. | -
- 2026-12-22 | check failed | `bash scripts/check.sh` exit 1: exit=1 / Found 1 error. | -
- 2026-12-22 | check failed | untracking a gitignored state file (`git rm --cached` in PR #17) deleted it from the working tree on the next `git pull` of a main that still tracked it; restored from a scratchpad backup, 2 lines rebuilt from mergedAt | .tientien/state/halt-asks.log
- 2026-12-22 | check failed | `bash scripts/check.sh` exit 1: check exit=1 | -
- 2026-12-22 | check failed | `bash scripts/check.sh` exit ?: Found 2 errors. | -
- 2026-12-22 | check failed | `bash scripts/check.sh` exit ?: Found 2 errors. | -
- 2026-12-22 | check failed | ad-hoc `python -X utf8` `write_text` on Windows wrote CRLF into CHANGELOG.md, decisions/log.md, prior-art.md (git warned; fixed with sed before commit); later writes used `newline=""` | references/windows.md
- 2026-12-22 | check failed | `bash scripts/check.sh` exit ?: FAILED tests/test_tt_scaffold.py::test_existing_files_are_kept - AssertionErr... / 1 failed, 400 passed in 77.24s (0:01:17) | -
- 2026-12-22 | check failed | `bash scripts/check.sh` exit ?: FAILED tests/test_tt_scaffold.py::test_existing_files_are_kept - AssertionErr... / 1 failed, 400 passed in 72.88s (0:01:12) | -
- 2026-12-22 | check failed | `bash scripts/check.sh` exit 1: exit=1 / Found 1 error. | -
- 2026-12-22 | check failed | commit 472a076 landed with `bash scripts/check.sh` exit 1 (ruff RUF002, a prime in a docstring): the check and `git commit` were chained with `;` instead of `&&`, so Gate 2 ran after a failure; fixed in the next commit | core/autonomy.md Gate 2
- 2026-12-22 | check failed | `bash scripts/check.sh` exit ?: Found 1 error. | -
- 2026-12-23 | check failed | `bash scripts/check.sh` exit 1: exit=1 / 1 failed, 438 passed in 89.70s (0:01:29) | -
- 2026-12-23 | check failed | `bash scripts/check.sh` exit 1: exit=1 / 1 failed, 438 passed in 89.62s (0:01:29) | -
- 2026-12-23 | check failed | `bash scripts/check.sh` exit 1: exit=1 / Found 1 error in 1 file (checked 30 source files) | -
- 2026-12-28 | check failed | false line by the friction hook: the check passed (788 passed), but the same command printed a test file holding `Exit code 1`, read as a failure | hooks/scripts/tt_hook.sh friction
