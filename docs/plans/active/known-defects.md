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
2026-12-30); on `feat/guards-that-hold`, 2026-12-30, each with a test that was
red before: D23, D35, D38 and D43 (a `TMPDIR` that names no folder ended the
hook before it could ask, so a push ran without a question; measured
2026-12-30) in step B2; D22, D26, D29, D31, D37, D25, D40 and D41 in step B3
of the [plan](improvement-roadmap.md); after the independent review of that
branch, D45 (the uninstall wrote and deleted through links that end outside
the project, and setup through a linked `.tientien/`); D36 on
`feat/codex-parity` (`tests/test_halt_guard_outward.py`, 2026-12-30); D46 on
`fix/codex-live-checks` (Codex's `$` menu listed the 19 fallbacks beside the router;
seen by the user, `tests/test_tt_doctor.py`, 2026-12-30); D47 on
`chore/release-0.8.0` (on Codex the hooks lost their approval when only `.git`
changed, since Codex hashes the whole installed folder and that was the
repository, [56793](https://github.com/openai/codex/issues/56793); a push ran,
seen by the user, `tests/test_codex_plugin.py`, 2026-12-31).

| ID | Defect | Fixed by |
|---|---|---|
| D19 | modes-v2 M1 does not reach the agent: the solo review lines live only in `references/agents.md`, which 0 of 2 dogfood runs opened (`core/triggers.md` 2 of 2). `evals/ev7` (high risk, security) gave no second-model suggestion; `evals/ev8` (medium) had no `no independent review (solo)` label and was tiered low. Measured 2026-12-22, k = 1 each, a1s | Partly: rows in `core/triggers.md` (Q4) and the router's solo bullet (Q5); rerun k = 3: ev7 2 of 3, ev8 1–2 of 3. Accepted 2026-12-22 (Q6 a, [plan](../completed/modes-v2.md)); open for AU15/AU17 (what is read before the first reply) and the next eval slice |
| D28 | A quote inside a quoted profile value is not read as YAML reads it: `['Don''t use npm, use pnpm']` still splits at the comma, and `[Don't use npm] # rule` stops with a message about the closing bracket. Measured 2026-12-28 (review of AU27); older than AU27 | Open |
| D30 | In this repo each push, PR or merge is logged twice in `halt-asks.log`: 17 of 40 asks (measured 2026-12-28), probably because the installed plugin and this repo's `.claude/settings.json` both run the guard (inferred) | Open: this repo only; the Q-E count uses the 40 |
| D39 | The session-state hook prints nothing when the session starts in a subfolder of the project, or above it; the halt guard searches upward. Measured 2026-12-30 | Open |
| D42 | Profile slips: `size_tiers: {small: 3}` prints a raw shell error and a wrong message; `done:make check` and a second `done:` line pass as `ok`; `plans: "docs/my plans"` is refused although the hook reads it. Measured 2026-12-30 | Open |
| D44 | `tt_guard.sh check` does not see a protected file that git ignores, nor an edit in a submodule or a nested repo that was already changed at the snapshot. Reproduced by a reviewer 2026-12-30. The other ways found then (a moved name with a space, `assume-unchanged`, a lost snapshot commit, a first commit) are fixed on `fix/review-findings` | Open: ignored files cannot simply be flagged, a test run writes caches there |
| D48 | `tt_run.sh` reports `ok` and exit 0 for a worker that returned nothing. Reproduced with a stand-in 2026-12-31, like D49 to D53 | Open: wave 0 of the [two hosts contract](../backlog/two-hosts.md) |
| D49 | A Builder's work does not reach the Lead: `worker.md` forbids the commit, `references/agents.md` merges the branch, git answers `Already up to date` | Open: the same |
| D50 | `tt_guard.sh` looks at one worktree: a write into the main folder, a commit left on a branch and a new git hook pass as `0 files touched` | Open: the same |
| D51 | `tt_run.sh` has no time limit, and stopping it leaves the worker running and unchecked | Open: the same |
| D52 | The throwaway copy of `tt_run.sh` can miss files without failing, and copies untracked `.env.*` files | Open: the same |
| D53 | `tt_run.sh` starts Codex for a role mapped to `claude` alone, can be started by a worker, takes a submodule for a linked worktree, and fails with `diff.noprefix` | Open: the same |
| D54 | `claude-opus-5-6` in the profile's `roles` becomes `model: opus-5-6` in the agent file. Whether Claude Code accepts it is not checked | Open: the same |
