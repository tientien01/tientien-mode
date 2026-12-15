# Known defects

Execution state, not product truth (SPEC P16, R51). Defects found by the
2026-12-10 review and later, with what fixes each. A fixed defect is
removed from this table (P16); IDs never change. Fixed so far: D1–D8 and
D13 in v0.1.1 ([plan](../completed/v0.1.1-fixes.md)).

| ID | Defect | Fixed by |
|---|---|---|
| D9 | "Size tier" drives Gate 1 but is defined nowhere | R30 (v0.2) |
| D10 | Init asks 6 questions (5 + AGENTS.md) and only about setup | R5, R29 (v0.2) |
| D11 | Capabilities mirror one engine; `language-review` picks the Python reviewer in a Go repo ("first candidate") | R9–R10 (v0.3) |
| D12 | `.agents/skills/` marks the repository-harness brick and is also the Codex install target | R34 (v0.3) |
| D14 | `cap:design` has candidates in `catalog/bricks.yaml` but no row in the `SKILL.md` router, so it is never reached | R47 (v0.3) |
| D15 | "Done" is defined only for code changes (done command, acceptance); explore, decision, docs, audit, investigation and operate tasks have no done evidence | R47–R48 (v0.3) |
| D16 | Nothing breaks the project `SPEC.md` into milestones: R12 names only the first one, `playbooks/milestone-ship.md` reads a "Done when" that nothing writes, and no step picks the next milestone or amends the spec. `templates/plan.md` has only a flat Progress list, no Spec or Tasks (R41, R43) | R50 (v0.3) |
| D17 | Scripts the agent runs (`doctor.py`, `detect.py`, `gen_roles.py`, `tt_guard.py`, `tt_run.py`) need Python, and `playbooks/init.md` runs them with `uv run`, so a user without Python or uv cannot finish init | not decided: runtime research pending (`SPEC.md` section 9) |

## Needs your input

- [ ] 2026-12-16 — D17: which runtime the agent-run scripts use (Python
  as today, Node/TypeScript, POSIX `sh`, or agent-only steps). Research
  first; no recommendation yet.
