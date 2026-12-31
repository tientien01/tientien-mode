---
name: decide
description: Make a design or technology choice with the user - at least two options compared against criteria and the project's Principles, a prototype only when an objective measure exists, a decision record the user approves. Use for "X or Y?", architecture, trade-offs, estimates.
---

# Decide (W3, SPEC R47)

The choice is always the user's (P13, P17); this step prepares it.

1. Clarify what is being decided, the constraints and who is affected;
   missing high-impact facts → `fallbacks/clarify/FALLBACK.md`.
2. Criteria: from the project `SPEC.md` Principles and the user's
   constraints (cost, team skills, scale, time, risk); say which weigh
   most and why.
3. Options: at least two real ones, including "keep what exists" when it
   is viable. For each: how it meets each criterion, its cost and its
   main risk. Sources as `../research-decision/SKILL.md` says (from this skill's folder):
   official documents and comparable projects, opened, each with link and date.
4. Prototype only when an objective measure can settle part of it (speed,
   size, a compatibility probe); measure each option the same way and
   state the noise. Taste and product fit are never "settled" by a
   prototype.
5. Estimate (when asked): a range with what drives it and what was
   assumed, never one number.
6. Recommend one option with the reason, and say what would change the
   recommendation. Wait for the user's choice.
7. Record it from `templates/decision.md` in the profile's `decisions`
   folder when all three hold: costly to undo, a later reader would ask why, a real
   alternative was rejected (SPEC R56); else one line in the plan. It holds the context, the
   alternatives, the choice, its consequences, the sources and what reopens it. A choice that changes a requirement also
   proposes the `SPEC.md` amendment (PARK until the yes).

## Done check

The choice is recorded, in a decision record or the plan, with at least two alternatives, the
criteria and the reasons, approved by the user; nothing built on the choice before that.
