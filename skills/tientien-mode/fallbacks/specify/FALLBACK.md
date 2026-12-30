---
name: specify
description: Write a feature's spec sized by its tier - user stories with priorities, Given/When/Then scenarios, FR and SC items - from the clarified intent. Use after clarify for medium or large work.
---

# Specify (SPEC R41)

Input: the clarified intent (`fallbacks/clarify/FALLBACK.md`), the project
`SPEC.md` Principles and the active milestone. Size tier from
`references/agents.md`.

1. Where it goes. Small: no spec; the task's acceptance in one line.
   Medium: add a `## Spec` section to the plan (`templates/plan.md`
   lists where it goes; the shape is `templates/feature-spec.md`). Large: a
   folder in the profile's `specs` (default `docs/specs/`) named
   `<NNN>-<short-name>` (NNN = the highest number there + 1), with
   `spec.md` from `templates/feature-spec.md`.
2. User stories: each with a priority (P1 = the MVP, then P2 …), and an
   independent test that shows the story working on its own.
3. Acceptance: Given / When / Then scenarios per story; each one must be
   checkable by a test or by running the app (`fallbacks/verify/FALLBACK.md`).
4. Requirements `FR-001 …` with MUST; success criteria `SC-001 …`,
   measurable and technology-free; edge cases; key entities; assumptions.
5. No implementation detail: no language, framework, file or API names.
   Those belong to the plan.
6. Unknowns: at most 3 `[NEEDS CLARIFICATION: question]` markers. More
   than 3, or one that changes scope or a story's priority → back to
   clarify, one question at a time; never guess scope (P17).
7. Show the spec. Large: wait for the user's "ok" on goal, stories and
   acceptance before the plan. Medium: do not wait here; Gate 1 covers
   it (`fallbacks/plan/FALLBACK.md` step 7).

## Done check

Every story has a priority, an independent test and at least one scenario;
every FR is testable; no implementation names; open markers ≤ 3; large: the
user said "ok".
