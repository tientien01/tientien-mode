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
own, `tests/test_tt_doctor.py`, 2026-12-30).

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
| D34 | The same medium feature stops for the user's "ok" three times on Codex (scope, spec, plan) and never on Claude Code, which opened the same three fallbacks and left no `skip:` line. The text can be read both ways: `clarify` and `specify` wait for an "ok" at medium, `core/autonomy.md` opens Gate 1 only for "authority-governed behavior", and it does not say whether building what `SPEC.md` already asks for counts. Measured 2026-12-30, one full run per host ([runs](../backlog/codex-acceptance.md#the-same-scenarios-on-claude-code-2026-12-30)); the cause is inferred | Open: [`one-approval.md`](one-approval.md) |
| D30 | In this repo each push, PR or merge is logged twice in `halt-asks.log`: 17 of 40 asks (measured 2026-12-28), probably because the installed plugin and this repo's `.claude/settings.json` both run the guard (inferred) | Open: this repo only; the Q-E count uses the 40 |
