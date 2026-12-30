---
name: clarify
description: Intent interview. Use before building from an idea, for a medium or larger feature or behavior change, when a high-impact part of the request is missing, or when the user says "clarify". One question at a time, each with a recommended answer; ends on the user's word or with the agent's recommendation.
---

# Clarify (intent interview, SPEC R29)

Runs: when starting from an idea, unless the idea is small and the user
says to skip the questions (`playbooks/start.md`, Skip); for an added or changed feature
of size medium or larger, or of high risk; whenever a high-impact category
below is Missing; on request. Setup values are never asked here (init has
its own one "ok?").

## Coverage

Mark each category Clear, Partial or Missing from what the user already
said and the repo shows. High impact: goal and users; in scope and out of
scope; done signal (acceptance); data and domain. Other: UX flow;
non-functional (performance, security, privacy, accessibility);
integrations; edge cases and failures; constraints and trade-offs;
terminology.

## Steps

1. Resume first: if `interview.md` exists in `.tientien/state/`, read it,
   say in one line which categories are clear and which are left, and
   continue with the next open question. Never ask again what it answers.
2. Ask one question at a time, highest impact × uncertainty first. Each
   question carries a recommended answer and a one-line reason; give
   options (a), (b), (c) when they help. The user may reply "ok" to take
   the recommendation.
3. Record each answer at once, before the next question: append
   `- Q: <question> → A: <answer>` under today's date in `interview.md`
   in `.tientien/state/` (create it with the coverage list at the top),
   and update the category's mark. "You decide" or "whatever you think"
   becomes an Assumption with the recommended answer.
4. Every 5 questions, one progress line: categories clear / partial /
   missing, and that the user can stop at any time.
5. Stop when the user says done, stop, enough or proceed (in any
   language), or when no high-impact category is Missing and the rest can
   be stated as Assumptions. Then give the recommendation in 3–5 lines:
   goal, non-goals, acceptance, next step. Wait for "ok" (P17); the user
   may keep going instead. Medium: do not wait here; Gate 1 covers it
   (`fallbacks/plan/FALLBACK.md` step 7).
6. Then (after the "ok" where one is due) the answers go into the spec's `## Clarifications`
   with the date, the Assumptions into `## Assumptions`: the project
   `SPEC.md` when starting from an idea, the plan's Spec section for
   medium work, the feature's `spec.md` in its spec folder for large work
   (`fallbacks/specify/FALLBACK.md` step 1). Then delete `interview.md`.
7. Settled terms (SPEC R55): each term an answer fixed (terminology
   category, or a name the user chose for a concept) gets one row in
   `GLOSSARY.md` at the repo root: `| **term** (also: other names) |
   meaning | where it is defined |`. Create the file with the first
   settled term (a `# Glossary` title and that table header), never
   empty (P9); a term already there is updated, not repeated.

## Done check

Every high-impact category is Clear or an Assumption the user saw, the
recommendation got the user's "ok" (medium: at Gate 1), and every answer is in
`## Clarifications`. Report which categories stayed Assumptions.
