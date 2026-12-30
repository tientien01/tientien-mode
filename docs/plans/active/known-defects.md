# Known defects

Execution state, not product truth (SPEC P16, R51). Defects found by the
2026-12-10 review and later, with what fixes each. A fixed defect is
removed from this table (P16); IDs never change. Fixed so far: D1–D8 and
D13 in v0.1.1; D9, D10, D17 in v0.2 ([plan](../completed/v0.2-onboarding.md)); D11, D12, D14,
D15, D16 in v0.3 ([plan](../completed/v0.3-spec-flow.md)); D18 on
`fix/d18-next-phase` (session-state hook names the next phase; the
resume case is `evals/ev6`, 2 of 2 wrote the Spec and no code,
2026-12-22); D20 on `feat/au24-host-brick` (`tt_resolve.sh` run from
the skill folder found no profile and printed only to stderr, so the
agent saw no candidate; `--root` is required now,
`tests/test_tt_resolve.py::test_root_is_required`, 2026-12-23); D24 on
`feat/profile-minimal` (the scaffold adds a missing `done` line,
`tests/test_profile_minimal.py`, 2026-12-28); D27 on
`feat/agents-block-rules` (a marker in a profile value stops the scaffold,
`tests/test_tt_scaffold.py`, 2026-12-28); D21 on
`feat/personal-profile` (the push guard runs in every folder,
`tests/test_halt_guard_hook.py`, 2026-12-28); D32 on
`feat/au30-start-the-program` (the eval grader took a scratch file written
outside the project for an edit, `tests/test_evals.py`, 2026-12-28); D33 on
`fix/d33-codex-fallbacks` (Codex offered the 19 fallbacks as skills of their
own, `tests/test_tt_doctor.py`, 2026-12-30); D34 on `feat/one-approval`
(medium work asked for approval three times on Codex and never on Claude
Code, `tests/test_one_approval.py` and [live runs](../completed/one-approval.md#validation),
2026-12-30).

| ID | Defect | Fixed by |
|---|---|---|
| D19 | modes-v2 M1 does not reach the agent: the solo review lines live only in `references/agents.md`, which 0 of 2 dogfood runs opened (`core/triggers.md` 2 of 2). `evals/ev7` (high risk, security) gave no second-model suggestion; `evals/ev8` (medium) had no `no independent review (solo)` label and was tiered low. Measured 2026-12-22, k = 1 each, a1s | Partly: rows in `core/triggers.md` (Q4) and the router's solo bullet (Q5); rerun k = 3: ev7 2 of 3, ev8 1–2 of 3. Accepted 2026-12-22 (Q6 a, [plan](../completed/modes-v2.md)); open for AU15/AU17 (what is read before the first reply) and the next eval slice |
| D22 | `tt_uninstall.sh` on a profile with a syntax slip assumes the default folders without saying so, so custom plans and decisions folders are missing from its "keep" lines. Nothing in them is deleted. Measured 2026-12-28 | Open |
| D23 | `tt_check.sh` prints `ok`, exit 0, for a missing authority file when `TMPDIR` names a folder that does not exist. Measured 2026-12-28 | Open |
| D25 | `overrides` for a catalog helper (`branch-review`) passes `tt_check.sh`, but `tt_resolve.sh` never prints it. Measured 2026-12-28 | Open |
| D26 | `tt_scaffold.sh` appends its block through a `CLAUDE.md` that links to a file outside the project, so that file changes. Measured 2026-12-28 (review of AU26); older than AU26 | Open |
| D28 | A quote inside a quoted profile value is not read as YAML reads it: `['Don''t use npm, use pnpm']` still splits at the comma, and `[Don't use npm] # rule` stops with a message about the closing bracket. Measured 2026-12-28 (review of AU27); older than AU27 | Open |
| D29 | `tt_scaffold.sh` replaces whole marker lines, so text after a marker on its line, or a byte order mark before one, is lost at a refresh. Measured 2026-12-28 (review of AU27); older than AU27 | Open |
| D31 | `tt_scaffold.sh` asks git from the project's folder (`git -C "$ROOT"`). When a project in a subfolder of a clone holds files that look like a bare repository, git could read that one and start the program its config names. Inferred 2026-12-28 from the same case measured in `tt_check.sh` (review of AU29); older than AU29 | Open |
| D30 | In this repo each push, PR or merge is logged twice in `halt-asks.log`: 17 of 40 asks (measured 2026-12-28), probably because the installed plugin and this repo's `.claude/settings.json` both run the guard (inferred) | Open: this repo only; the Q-E count uses the 40 |
| D35 | `tt_guard.sh` passes a builder that moves a protected test when the move is committed: `git mv tests/a.py src/moved.py`, commit, then `check builder <snapshot> --protect 'tests/*' --allow 'src/*'` prints `ok`, exit 0. Uncommitted, it is caught. Measured 2026-12-30, twice. Cause: rename detection hides the old path (inferred) | Open: step B2 of the [plan](improvement-roadmap.md) |
| D36 | The halt guard says nothing for `git merge feat` on `main` when the repo has no `origin` and the profile no `default_branch`; `tt_check.sh` does not mention it. With the branch known, `git pull origin feat`, `git fetch . feat:main`, `git branch -f main feat`, `git reset --hard feat` and `git rebase feat` still pass. Measured 2026-12-30, the first case twice | Open: the first case in step B2, the others in step D |
| D37 | `tt_uninstall.sh --apply` turns every CRLF of the user's `AGENTS.md` into LF and adds an empty line at the end, while it prints that the text is kept. Measured 2026-12-30, twice | Open: step B3 |
| D38 | The usage in the header of `tt_guard.sh` (`snapshot > before.txt`) fails its own check when run in the repo: the new file counts as a change by a read-only role. Measured 2026-12-30 | Open |
| D39 | The session-state hook prints nothing when the session starts in a subfolder of the project, or above it; the halt guard searches upward. Measured 2026-12-30 | Open |
| D40 | `tt_resolve.sh --host <misspelt>` exits 0 and drops every brick without a warning. Measured 2026-12-30 | Open |
| D41 | Instructions that disagree or lead nowhere, read 2026-12-30: `SKILL.md` allows only Scout subagents in solo, `fallbacks/review` and `milestone-ship.md` order a reviewer; `playbooks/start.md` lists Gate 1 for large work only; the uninstall row of `SKILL.md` names a path that is not in a user's project; the `AGENTS.md` block names `/tientien-mode`, which is not the command of a plugin install or of Codex; `cap:branch-review`, `rescue`, `arena-build` and `docs-lookup` never appear in the resolver's output; `agents.md` cites a `worker.md` rule in the wrong file | Open: step B3 |
| D42 | Profile slips: `size_tiers: {small: 3}` prints a raw shell error and a wrong message; `done:make check` and a second `done:` line pass as `ok`; `plans: "docs/my plans"` is refused although the hook reads it. Measured 2026-12-30 | Open |
