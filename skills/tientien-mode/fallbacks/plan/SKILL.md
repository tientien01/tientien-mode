---
name: plan
description: Turn an approved spec into a technical plan, checked against the project's SPEC.md Principles before and after design. Use for medium or large work after specify.
---

# Plan (SPEC R42)

Input: the approved spec, the project `SPEC.md` Principles, the code the
change touches (read through `cap:explore` or a Scout for many files).

1. Where it goes: the plan's `## Plan` section, from `templates/plan.md`,
   in the profile's `plans` folder (large work too: the plan file links
   its spec folder).
2. Technical context: language, dependencies, storage, test tools,
   platform; unknowns as `NEEDS RESEARCH`, settled by reading or a probe
   (large: in `research.md` of the spec folder).
3. Principles check before design: each MUST and SHOULD in `SPEC.md`,
   kept or not. A MUST that cannot be kept → PARK (`core/autonomy.md`).
4. Design: the smallest coherent change; the files it touches; large work
   adds `data-model.md` or `contracts/` only when the design needs them.
   Recount the files: the size tier may change.
5. Principles check after design. A violation is removed, or justified in
   the complexity table (why needed, simpler option rejected because).
6. Risks with rollback, and Unknowns with how each is found out.
7. Gate 1 when the size tier is large or authority is touched: show the
   plan, wait for the yes. Otherwise proceed and log the choice.

## Done check

Both principles checks written; every violation removed or justified; the
files named; Gate 1 passed when required.
