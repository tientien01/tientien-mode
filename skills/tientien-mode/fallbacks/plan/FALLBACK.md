---
name: plan
description: Turn a spec into a technical plan, checked against the project's SPEC.md Principles before and after design. Use for medium or large work after specify.
---

# Plan (SPEC R42)

Input: the spec (approved when large), the project `SPEC.md` Principles, the code the
change touches (read through `cap:explore` or a Scout for many files).

1. Where it goes: add a `## Plan` section to the plan in the profile's
   `plans` folder (`templates/plan.md`; large work too: the plan file
   links its spec folder).
2. Technical context: language, dependencies, storage, test tools,
   platform; unknowns as `NEEDS RESEARCH`, settled by reading or a probe.
3. Principles check before design: each MUST and SHOULD in `SPEC.md`,
   kept or not. A MUST that cannot be kept → PARK (`core/autonomy.md`).
4. Design: the smallest coherent change; the files it touches. Extra
   artifacts only on their signal (SPEC R41), whatever the tier: a data
   model when stored data needs a migration, contracts when an interface
   breaks, research when a new dependency or an open technical choice is
   in play. Medium: subsections of `## Plan`; large: `data-model.md`,
   `contracts/`, `research.md` in the spec folder. Recount the files:
   the size tier may change. Hard to undo, costs money, holds data that matters or is used by
   others: write its yardstick now (`references/yardstick.md`), from official documents.
5. Principles check after design. A violation is removed, or justified in
   the complexity table (why needed, simpler option rejected because).
6. Risks with rollback, and Unknowns with how each is found out.
7. Large or high risk, in team mode, with a second model the profile allows: let it
   question the plan first (`references/agents.md`, Second model), by what
   `../challenge-plan/SKILL.md` asks. Prove or drop each
   point; the plan shown to the user names what changed. Not available: go on.
8. Gate 1 when the size tier is medium or large, a security-sensitive
   area is touched, or an authority file changes: explain the plan in the chat
   as `../explain/SKILL.md` says for a plan, without being asked; wait for
   the yes, edit no code before it. Medium: this is the only approval, so
   one message holds goal, non-goals, acceptance scenarios, the yardstick, plan, the
   choices the user would notice and the assumptions. Small work without those
   signals: proceed and log the choice. A plan listed in an approved milestone
   contract has its yes already, within the limits in `core/autonomy.md`.

## Done check

Both principles checks written; every violation removed or justified; the
files named; each extra artifact has its signal named; Gate 1 passed when
required.
