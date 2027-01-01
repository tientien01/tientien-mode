<!-- TIENTIEN:BEGIN -->
## Working with coding agents (tientien-mode)

- Rules outside this block win over it.
- Done command: `bash scripts/check.sh`. Run it before every commit; show its result lines.
- It fails or did not run: say `not done` and why.
- Tools: Use uv; never pip install.
- Authority: `SPEC.md`, `docs/spec/`, `skills/tientien-mode/references/work-types.md`. These win; report a conflict, never resolve it.
- Plans: `docs/plans/active`. Decisions: `docs/decisions`.
- Commit only on a feature branch, one logical step each.
- Ask the user before a push, pull request, merge, tag or deploy.
- Never read `.env*` or credentials.
- Only the user starts the working mode, by calling the `tientien-mode`
  skill with a task; agents cannot start it: without it, follow the lines above.
<!-- TIENTIEN:END -->

## This repo

tientien-mode is a working contract for coding agents, shipped as a Claude
Code plugin and an Agent Skill: it decides who does what, when to stop for
the human, and what evidence counts as done; *how* is delegated to
installed packs (bricks), with a built-in fallback per phase. This repo
develops the plugin and dogfoods it (`.tientien/profile.yaml`).

- Authority: `SPEC.md` (principles P1–P20; requirements R1–R62 by area
  in `docs/spec/`, indexed in its section 6), and
  `skills/tientien-mode/references/work-types.md` for the W1–W8 and
  S1–S21 tables SPEC links there. They win over README and code. One line per
  defined term in `GLOSSARY.md`.
- Execution state: `docs/plans/active/` (known defects: D19, D30,
  D44, D58 open); not started, blocked or held: `docs/plans/backlog/`. Decisions: `docs/decisions/log.md`.
- The source of the skill is `skills/tientien-mode/` in this repo. The
  plugin installed in the host may be an older version: when a rule here
  and the installed skill differ, this repo's files are the ones to edit.

## Layout (`S/` = `skills/tientien-mode/`)

| Path | What it is |
|---|---|
| `S/SKILL.md` | The router: start, first reply (R3), mode, routing table |
| `S/core/` | `principles.md`, `autonomy.md` (PROCEED/PARK/HALT, Gate 1, Gate 2), `triggers.md` |
| `S/references/` | `work-types.md` (S1–S21, W1–W8, Done evidence), `agents.md` (roles, risk and size tiers, evidence), `windows.md` |
| `S/catalog/bricks.yaml` | Bricks, runtimes, host terms, capabilities with candidates and fallbacks, helpers |
| `S/fallbacks/<phase>/FALLBACK.md` | One per capability, each ending in `## Done check` |
| `S/playbooks/` | start, init, adopt, join, next, undo, plugins, recommend, harness-improvement, milestone-ship |
| `S/roles/`, `S/worker.md` | Vendor-free role contracts; rules every subagent reads first |
| `S/adapters/` | `hosts/<host>.md`, `second-model/<provider>.md`: the only files besides the catalog that name a host or engine |
| `S/templates/`, `S/scaffold/` | Files written into users' projects; `scaffold/manifest.txt` lists them |
| `S/scripts/*.sh`, `S/hooks/scripts/tt_hook.sh` | What users run: POSIX `sh` only |
| `skills/work-report/` | A skill of its own beside the router: writes a report; `S/scripts/tt_report.sh` checks it |
| `skills/review-work/`, `skills/fact-check/`, `skills/challenge-plan/` | The same: judges finished work; follows claims to their source; questions a plan before the yes |
| `skills/red-team/`, `skills/recover-task/`, `skills/postmortem/` | The same: attacks a running product; sorts work that broke off; traces a failure through the checks it passed |
| `skills/capture-knowledge/`, `skills/evaluate-skill/` | The same: keeps lessons by topic; measures a skill, the trial that `make-skill` and `improve-skill` use |
| `skills/explain/` | The same: explains a plan, a change or a reply to the person |
| `skills/make-skill/` | The same: makes a skill after the offer in `S/core/triggers.md` and the user's yes |
| `hooks/`, `.claude-plugin/` | Plugin manifest and hook registration for Claude Code |
| `skills/.codex-plugin/`, `.agents/plugins/` | The same for Codex, which installs `skills/` alone: it trusts a hook for the exact bytes of the folder, `.git` included |
| `scripts/` | Dev tooling for this repo: `check.sh` (only the doc tests when nothing but notes changed), `check_quick.sh` (while editing), `doctor.py`, `common.py`, `install.sh` |
| `tests/` | pytest over the scripts, hooks, catalog, docs and SPEC |

## Invariants the checks enforce

Break one and `bash scripts/check.sh` fails; fix the cause, never the check.

- Portable files (router, `core/`, `references/`, `playbooks/`,
  `fallbacks/`, `roles/`, `worker.md`) name no engine, host, project term
  or default branch name; engine names live in the catalog, host terms in
  that host's adapter (`doctor.py`, SPEC R11, R40).
- `S/SKILL.md` stays at or under 100 lines (`doctor.py`).
- Nothing under `skills/` is Python; user-run scripts are POSIX `sh` with
  `git`, `awk`, `sed`, `grep` and must work with BSD tools (macOS CI) and
  Git Bash (Windows CI) (R36, R54).
- Every `cap:<id>` exists in the catalog; every capability has a fallback
  file with `## Done check`; a second-model candidate is never
  `start: model` (`doctor.py`, R10, R18, R33).
- A brick entry that is recommendable has all of `repository`, a pinned
  `commit`, `install`, `adds` (`doctor.py`, R32).
- Every term `SPEC.md` sections 2–6 defines in bold, and every catalog
  capability, has a `GLOSSARY.md` line (`tests/test_glossary.py`).
- Links in README, SPEC and `docs/` resolve, sections included
  (`tests/test_doc_links.py`).
- Every "Enforced by" cell in SPEC section 3 names a file that exists, or
  says "text only" (`tests/test_spec_enforced.py`).
- `work-types.md` has a row for every S1–S21 and W1–W8 (`doctor.py`).
- Scaffold, uninstall, guard, run, check and hook scripts keep their tested
  behaviour (`tests/test_tt_*.py`, hook tests).

## How to change common things

- A requirement: edit `SPEC.md` and append the decision to
  `docs/decisions/log.md` (dated, `(user)` or `(auto)`) in the same commit.
  Never change the authority without the user's yes.
- A new term: add its `GLOSSARY.md` line in the same commit.
- A new pack: follow `docs/map-a-pack.md` (data only, no code); notes with
  date and commit go in `docs/research/prior-art.md`.
- A role: edit `S/roles/<role>.md`, then `sh S/scripts/gen_roles.sh --root <project>`.
- A file the scaffold writes: edit `S/scaffold/` and `manifest.txt`; keep
  `tests/test_tt_scaffold.py` and `tests/test_tt_uninstall.py` green.
- A lesson from friction: `S/playbooks/harness-improvement.md`; encode it as
  a test, script or hook before prose, with a positive and a negative
  proof (R28). A new hook starts in the project's `.claude/settings.json` (R53).
- A release: bump the version in `.claude-plugin/plugin.json`, `skills/.codex-plugin/plugin.json`,
  `.claude-plugin/marketplace.json` and `pyproject.toml`, add a
  `CHANGELOG.md` entry, and move the finished plan to
  `docs/plans/completed/` with its Result (`S/playbooks/milestone-ship.md`).

## Working rules

- Tooling: `uv` only (`uv sync`, `uv run ...`); never `pip install`.
- Claims carry a label: `measured`, `inferred`, `guess` (P14). A local pass
  is not a CI run (P15). Final reports end in "Done evidence".
- Docs describe the product as it is now; history lives in git, the
  CHANGELOG and completed plans (P16).
- Push, PR, merge into the default branch and tags wait for the user (HALT).
- On Windows, read `S/references/windows.md` once per session.

## Prior art

For unfamiliar or complex features, research existing open-source projects on GitHub before implementing. Compare their approaches, architecture, licenses, and trade-offs. Choose the most suitable solution for the current project instead of reinventing the wheel.
