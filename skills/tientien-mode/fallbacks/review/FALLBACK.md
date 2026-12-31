---
name: review
description: Review a diff by its risk tier with a read-only reviewer in a fresh context; findings count only with evidence. Use after verify, and for "review my branch" or a security-sensitive diff.
---

# Review

Input: the diff (working tree or branch against the default branch), its
risk tier (`references/agents.md`), the spec or task it serves.

1. Roles by risk tier: low, self-review; medium, one independent
   reviewer; high, a Test-author first and a cross-model review when the
   profile allows a second model (`data_consent`) and it is available; it runs
   beside the reviewer on the host, never in its place. Solo: no role of its
   own runs; self-review, plus the read-only `cap:review` candidates that
   resolve (high: all, medium: the first, low: none). None does: the report says `no independent review (solo)`
   (`references/agents.md`, Risk tiers).
2. Independent reviewer (team): a read-only subagent (the Reviewer role,
   `roles/reviewer.md`), kicked off per `worker.md` with the diff's scope
   and the spec. Every `cap:review` candidate that resolves runs beside
   it, in parallel.
3. Security: when the diff touches user input, external calls, file
   paths or secrets, add `cap:security-review`, or the same reviewer
   (solo: self-review) focused on those four.
4. A finding counts only with evidence (`references/agents.md`,
   Evidence); otherwise it is "not verified" and nothing changes.
5. Triage: act (defect with evidence), consider (judgment), dismiss (no
   evidence or out of scope). Fixes go back through implement; a
   re-review covers only the fix diff.
6. Stop after two review-fix rounds, or earlier when a round finds no new
   verified high or medium finding.

## Done check

The tier's roles ran; each accepted finding has evidence and a fix (or a
reason it stays); no accepted high or medium finding is open.
