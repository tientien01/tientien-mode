# Changelog

## 0.1.1 — 2026-12-16

Fixes from the 2026-12-10 review (SPEC section 7, v0.1.1).

- Hooks are one POSIX `sh` script, no Python; each can be turned off in the
  profile (`hooks:`); the context warning fires at 40 % of
  `context_window`. Without `sh` (Windows without Git Bash), init and
  doctor say how to get it.
- Data consent lives in the profile (`data_consent`); `tt_run.py` refuses
  to send diffs to a provider not listed there.
- One commit rule (Gate 2); the default branch is read from git, never
  assumed; merging into it is always a stop.
- Second-model rescue asks first in every mode; one merge rule for every
  vendor; Reviewer and Skeptic see uncommitted work.
- `core/` states P13 (defaults are not authority), P14 (one label set:
  measured, inferred, guess) and P15 (evidence levels).
- `doctor.py` checks the R40 leaks (default branch, one user's consent or
  home folder, host terms, `start: model`) and runs on this repo in
  `scripts/check.sh` and CI; scripts print one-line errors, no tracebacks.
- `SPEC.md` split: prior art, decisions and known defects moved to `docs/`.

## 0.1.0 — 2026-12-02

First release as a plugin, extracted from the LuatGT-RAG repo with its
history.

- Claude Code plugin and marketplace manifests; hooks through
  `${CLAUDE_PLUGIN_ROOT}`, silent in projects without `.tientien/`.
- Capability routing: `catalog/bricks.yaml` names engines; the portable core
  names none (enforced by `scripts/doctor.py`).
- Adapters for Claude Code and Codex; `scripts/install.py` copies the skill
  for Codex and Cursor.
- First run without a profile: `playbooks/init.md` + `scripts/detect.py`;
  shipped templates (profile, plan, decision, friction log).
- Provider-free roles (Builder, Test-author, Reviewer, Skeptic, Scout) with
  per-runtime agent files from `scripts/gen_roles.py`; when the skill lives
  outside the project, the worker rules are copied into each agent file.
- Scripts declare `pyyaml` inline (PEP 723) and run with `uv run`.
