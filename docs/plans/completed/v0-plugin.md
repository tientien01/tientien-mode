# Execution Plan: tientien-mode v0 plugin

Date: 2026-12-02

## Status

Completed 2026-12-02 (pushed to github.com/tientien01/tientien-mode,
release 0.1.0). Next milestones: `SPEC.md` section 7.

## Outcome

A public repo that installs tientien-mode as a Claude Code plugin (its own
marketplace) and copies the same skill into Codex and Cursor; a new
project gets a valid `.tientien/profile.yaml` from `playbooks/init.md`
with no engine installed.

## Context

- Extracted from the LuatGT-RAG repo (`.claude/skills/tientien-mode`,
  history kept with `git subtree split`, 10 commits).
- Design notes: `docs/design.md` (copied from LuatGT
  `docs/plans/active/tientien-mode-design.md`, 2026-12-02).
- Host formats checked 2026-12-02: Claude Code plugins reference
  (`.claude-plugin/plugin.json`, `hooks/hooks.json`, `${CLAUDE_PLUGIN_ROOT}`,
  `claude plugin validate`); Codex skills (`.agents/skills`); Cursor skills
  (`.cursor/skills`, `~/.cursor/skills`).

## Scope

In scope: plugin layout, manifests, hooks, inline script dependencies,
shipped templates, `playbooks/init.md` + `scripts/detect.py`, install
script for Codex and Cursor, tests and CI, README, MIT license.

Out of scope: `tt-start` scaffold, adapters beyond Claude Code and Codex,
automatic brick suggestions, replacing LuatGT's in-repo copy.

## Approach

1. Import history; move the skill to `skills/tientien-mode/`, fallback
   skills to `fallbacks/`.
2. Remove LuatGT coupling: paths, wording, templates shipped in the skill,
   `templates` and `workflow` optional in the profile.
3. Scripts declare `pyyaml` inline (PEP 723) and run with `uv run`.
4. `playbooks/init.md` + `scripts/detect.py`: first run without a profile.
5. Plugin manifests, `hooks/hooks.json`, `scripts/install.py`.
6. Tests (ported + new), CI, README, LICENSE, CHANGELOG.
7. HALT: user confirms creating the public GitHub repo and pushing.

## Risks And Recovery

- Hook command `python` is missing on some machines (`python3` only):
  documented in README; hooks are optional accelerators.
- Codex user-level skill path not confirmed: install script takes
  `--dest`; default is the repo-level `.agents/skills`.
- Recovery: local repo only until the push; every step is a commit.

## Progress

- [x] 1. Import history and move the skill (936e37e).
- [x] 2. Remove LuatGT coupling (b0ed909).
- [x] 3. Inline script dependencies (62b5ea5).
- [x] 4. Init playbook and detect script (b89ac1f).
- [x] 5. Manifests, hooks, install script (372489e, ceb30d0).
- [x] 6. Tests, CI, README, LICENSE, CHANGELOG (4f90085).
- [x] 7. Public repo and push (user's OK): github.com/tientien01/tientien-mode.

## Decisions

- 2026-12-02 (user): name `tientien-mode`; keep history (subtree split);
  scripts use PEP 723 inline deps with `uv run`; v0 targets Claude Code +
  Codex, Cursor gets the skill copy only; public repo on the user's
  account; license chosen by the agent.
- 2026-12-02 (auto): MIT license — shortest permissive license, the usual
  choice for Claude Code plugins; no patent clause needed for prose and
  small scripts.
- 2026-12-02 (auto): scripts and hooks stay inside the skill folder, not
  at the plugin root — Codex and Cursor installs copy only the skill
  folder, and every relative path keeps working.
- 2026-12-02 (auto): repo-local git email is the GitHub noreply address,
  so the public history does not add the user's personal email.
- 2026-12-02 (auto): plugin bug found by the ported tests and fixed:
  gen_roles and tt_run assumed the skill lives inside the project; outside
  it (plugin cache) they now copy worker.md into each agent file, since the
  cache path changes per version.
- 2026-12-02 (auto): hooks stay silent in projects without `.tientien/`,
  because a plugin's hooks run in every project.
- 2026-12-02 (auto): own short templates instead of copying LuatGT's,
  which come from the vendored repository-harness.

## Needs your input

- [x] 2026-12-02 — The imported history has one commit (8843fbf, the
  first) authored with the personal gmail address. Options: (a) rewrite
  that author email to the noreply address before the first push; (b)
  keep it. Recommend (a): the repo is public and history is permanent.
  Blocks: step 7.

## Validation

- `uv run pytest`, `uv run ruff check .`, `uv run mypy skills`.
- `claude plugin validate .` passes.
- Doctor and init on a fresh fixture project (no engine, `bricks: []`).

## Result

Local, 2026-12-02: `bash scripts/check.sh` → ruff clean, mypy strict clean
(15 files), 57 tests pass, `claude plugin validate .` passed (one warning:
no icon). Not verified: an install from the marketplace, Codex and Cursor
loading the copied skill, CI on GitHub: first run 46813552911 green on
ubuntu-latest and windows-latest. History rewritten before the push: the
first commit's author and committer email is the noreply address (user
chose (a)); tree unchanged.
