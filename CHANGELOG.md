# Changelog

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
