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
seen by the user, `tests/test_codex_plugin.py`, 2026-12-31); on
`feat/two-hosts`, 2026-12-31 (wave 0 of the [contract](../completed/two-hosts.md), which says what
each was): D48, D49, D51, D52, D53 (`tests/test_tt_run.py`), D50
(`tests/test_tt_guard.py`), D54 (`tests/test_gen_roles.py`; whether Claude Code took the
short name was not checked), D28 and D42 (`tests/test_tt_check.py`); on `feat/two-hosts-2`, 2026-12-31, D39 (the session
state in a subfolder, `tests/test_session_state_hook.py`; started above the project it still
prints nothing, since no project is named).

| ID | Defect | Fixed by |
|---|---|---|
| D19 | modes-v2 M1 does not reach the agent: the solo review lines live only in `references/agents.md`, which 0 of 2 dogfood runs opened (`core/triggers.md` 2 of 2). `evals/ev7` (high risk, security) gave no second-model suggestion; `evals/ev8` (medium) had no `no independent review (solo)` label and was tiered low. Measured 2026-12-22, k = 1 each, a1s | Partly: rows in `core/triggers.md` (Q4) and the router's solo bullet (Q5); rerun k = 3: ev7 2 of 3, ev8 1–2 of 3. Accepted 2026-12-22 (Q6 a, [plan](../completed/modes-v2.md)); open for AU15/AU17 (what is read before the first reply) and the next eval slice |
| D30 | In this repo each push, PR or merge is logged twice in `halt-asks.log`: 17 of 40 asks (measured 2026-12-28), probably because the installed plugin and this repo's `.claude/settings.json` both run the guard (inferred) | Open: this repo only; the Q-E count uses the 40 |
| D44 | `tt_guard.sh check` does not see a file that git ignores, unless `--protect` names it in full, nor an edit in a submodule or a nested repo that was already changed at the snapshot. Reproduced by a reviewer 2026-12-30; the named file fixed 2026-12-31 | Open: ignored files cannot simply be flagged, a test run writes caches there |
| D55 | `tt_run.sh` does not notice a lost connection: it waits for its time limit (30 minutes by default) and then leaves the vendor alone for an hour. Nothing false is reported. Measured 2026-12-31, one run with the network cut while Codex was building | Fixed on `docs/steady-and-fast`, 2026-12-31 ([plan A](steady-and-fast.md)): `tests/test_tt_run.py` and one live cut per vendor |
| D56 | `tt_guard.sh check` says `ok, 0 files touched` when git cannot read a file the worker wrote (git's error goes to the screen). Seen 2026-12-31 on native Windows, with a worktree inside a folder made by Python's `mkdtemp`, whose files belong to the sandbox's own user. `tt_run.sh` catches it one step later when the worker says `done` ("what it left cannot be read", exit 3) | Open: outside the file list of that plan |
| D57 | On Ubuntu 26.04 two sessions could lead, and two writers start, at the same moment. Its `mkdir` (uutils coreutils; read in the source of 0.8.0) answers "made" to both when they ask at once, and the locks of `tt_lead.sh` and `tt_run.sh` were a `mkdir`. Seen on CI 2026-12-31 (runs 52920452573 and 52922613137) | Repaired 2026-12-31: the winner also has to create a file under `set -C`; tests with such a `mkdir` were red before. Closed when CI on Ubuntu is green |
