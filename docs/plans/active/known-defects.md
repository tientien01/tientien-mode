# Known defects

Execution state, not product truth (SPEC P16, R51). Defects found by the
2026-12-10 review and later, with what fixes each. A fixed defect is
removed from this table (P16); IDs never change. Fixed so far: D1–D8 and
D13 in v0.1.1; D9, D10, D17 in v0.2 ([plan](../completed/v0.2-onboarding.md)); D11, D12, D14,
D15, D16 in v0.3 ([plan](../completed/v0.3-spec-flow.md)).

| ID | Defect | Fixed by |
|---|---|---|
| D18 | Resuming a medium plan with Outcome and Progress but no Spec, tientien-mode started by its slash command skipped clarify and specify and wrote the code in 1 of 2 runs on the current branch and 1 of 2 on the version before it; that old-version run also committed on `main` (Gate 2). Measured 2026-12-22, T008 of [size-tier-v2](../completed/size-tier-v2.md) Result; neither run read `fallbacks/session/SKILL.md`. | Fix on `fix/d18-next-phase` (2026-12-22): the session-state hook names the first missing Spec, Plan or Tasks section of a template-shaped plan as its next phase; hook tests pass both ways. Open until a rerun of the T008 resume case shows clarify or specify, no code, in 2 of 2 |
