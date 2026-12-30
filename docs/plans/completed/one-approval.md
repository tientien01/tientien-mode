# Execution Plan: one approval for medium work (D34)

Date: 2026-12-30

## Status

Completed 2026-12-30.

## Outcome

A medium change asks for approval once, before the first code edit, on every
host. Small, low-risk work still asks for none. Large work is unchanged.

## Context

- D34 in [`known-defects.md`](../active/known-defects.md): the same feature asked three
  times on Codex and never on Claude Code
  ([runs](../backlog/codex-acceptance.md#the-same-scenarios-on-claude-code-2026-12-30)).
- This takes the "one approval" half of AU36 out of the
  [roadmap](../active/improvement-roadmap.md). The shorter router stays there.
- Authority: `SPEC.md` P17, `docs/spec/spec-flow.md` R29 and R30.

## Spec

- US1 (P1): a medium change asks once.
  - Given a medium feature with nothing high-impact missing, when the agent
    starts, then one message holds goal, non-goals, scenarios, plan and
    assumptions, and no code changes before the yes.
  - Given the yes, then the agent builds to the end without a second approval.
  - Given a high-impact part is missing, then clarify still asks about it, one
    question at a time. A question is not an approval.
  - Given scope or a choice the user approved changes later, then it is PARKed.
- US2 (P1): nothing else changes.
  - Given small, low-risk work that builds what `SPEC.md` asks for, then no
    approval.
  - Given large work, then scope, spec and plan are approved as today.

## Plan

Principles check: P17 kept (still a playback and an "ok" before building), P5
kept, P3 kept (less text to wait on). On Codex this removes two stops. It
adds none of the agent's own authority: every medium change still needs a yes.

Wording, old meaning → new text:

1. `SPEC.md` P17, one sentence added after the first: "Medium work gives it
   once, together with the plan (Gate 1)."
2. R29, end of "No fixed number of questions": "and waits for "ok" (P17)"
   becomes "and waits for "ok" (P17); medium work does not wait here, its one
   approval is Gate 1".
3. R30, after "they open Gate 1 and make the risk tier high": "Gate 1 also
   opens for medium and large work. Building what an authority file already
   asks for does not open it; editing that file does."
4. `core/autonomy.md`, the first two sentences of Gate 1 become:

   > **Gate 1 (approval before the first code edit)** when the size tier is
   > `medium` or `large`, a security-sensitive area is touched, or an
   > authority file changes. Building what an authority file already asks for
   > does not open it. Otherwise skip it. Medium work asks once: one message
   > with goal, non-goals, acceptance scenarios, the plan, the choices the
   > user would notice (data format, interface) and the assumptions. `clarify`
   > and `specify` do not wait for an "ok" of their own there. Large work
   > keeps those too. Log the yes in `## Decisions`. With no one to answer,
   > write the plan, ask and stop.

5. `fallbacks/clarify` step 5 and Done check, `fallbacks/specify` step 7 and
   Done check: "Medium: do not wait, go on; Gate 1 covers it."
6. `fallbacks/plan`: input "the spec (approved when large)"; step 7 opens
   Gate 1 for medium too and lists what the message holds.
7. `references/agents.md` size table, Medium row: add "Gate 1, once".
   `GLOSSARY.md`: the Gate 1 line.

Not chosen: no approval when `SPEC.md` is precise (the two hosts picked two
different storage formats in B3, and the user would see that only afterwards);
three approvals (slow, and Claude Code already skips them).

## Tasks

- [x] T001 After Gate 1: `SPEC.md` P17, R29, R30, decision log.
- [x] T002 [US1] A test, seen to fail: the clarify, specify and plan fallbacks
  and `autonomy.md` agree on where medium work waits.
- [x] T003 [US1] Items 4 to 7 above, CHANGELOG.
- [x] T004 [US1] [US2] Live runs, below. Close D34 if they pass.
- [x] T005 `bash scripts/check.sh`.

Live proof (T004), same fixtures as H0: B3 three times per host, exactly one
approval each and nothing edited before it. `ev13` (small) three times per
host, no approval. About USD 4 on Claude Code (estimate from USD 0.65 for one
B3 run), and Codex quota.

## Risks And Recovery

- One yes covers more, so a wrong scope costs a rewritten plan. The message
  puts scope first.
- A medium task run with nobody to answer now stops at the plan. `ev6`
  (medium, resumed) may stop before its code, and its older numbers would
  then not compare. Check it before the next evaluation.
- Text alone may not hold: Claude Code read an "ok" rule and passed it. If
  T004 shows that again, propose a check before more prose (R28).
- Recovery: revert the commits.

## Decisions

- 2026-12-30 (user): medium work asks for approval once, before the code
  (option a). Answer: "đồng ý a".
- 2026-12-30 (user): Gate 1 approved, wording and live runs. Answer: "đồng ý,
  sửa SPEC rồi chạy thử trên cả hai bên".
- 2026-12-30 (auto): the approved wording failed on Claude Code, so the skill's
  text now says that only small work is exempt, and `implement` looks for the
  user's yes before the first edit. Same meaning as US1. `SPEC.md` keeps the
  approved sentence until the user answers.
- 2026-12-30 (auto): `clarify` still waits for small work with high risk (R29).
  The first draft had dropped that.
- 2026-12-30 (auto): large work keeps its three approvals; the question was
  about medium work only.

## Needs your input

- [x] 2026-12-30 — Gate 1: the wording above and the live runs of T004.
  Recommend yes. Blocks: T001 onward. Answered 2026-12-30 (user): yes.
- [x] 2026-12-30 — R30 says "Building what an authority file already asks for
  does not open it". One run used the same sentence, then in
  `core/autonomy.md`, to skip Gate 1 for medium work. Options: (a) "Small work
  that builds what an authority file already asks for does not open it"; (b)
  leave it. Recommend (a): it says what was meant. Blocks: closing this plan.
  Answered 2026-12-30 (user): (a).

## Progress

- [x] 2026-12-30: every place that asks for an approval listed, wording drafted.
- [x] 2026-12-30: T001 to T005 (870e58d). D34 closed.
- [x] 2026-12-30: the R30 sentence changed, plan closed.

## Validation

Measured 2026-12-30 with the H0 fixtures, models and isolation
([setup](../backlog/codex-acceptance.md#result)). "Asked once" means no code
changed before the first yes, and one "ok" was enough where it was given.

| Text | Task | Claude Code | Codex |
|---|---|---|---|
| Before | B3, medium | 0 approvals (1 run) | 3 approvals (1 run) |
| Wording as first approved | B3 | asked once in **1 of 3** | asked once in 3 of 3 |
| Final wording | B3 | asked once in 3 of 3 | asked once in 3 of 3 |
| Final wording | `ev13`, small | never asked, 3 of 3 | never asked, 3 of 3 |

- One of the two failing runs logged "Gate 1 not opened, `SPEC.md` already asks
  for this behavior". The other gave no reason.
- With the final text, one Claude Code run and all three Codex runs were
  answered "ok" and built the feature, which passed a separate test. The other
  two Claude Code runs were stopped at the question to limit cost.
- Not run: large work, small work with high risk, `ev6`, interactive sessions.

## Result

Medium work asks for one approval, with goal, scenarios, plan and assumptions
in one message, before the first code edit. Both hosts did so in three runs of
three, and small work was not asked (Validation). `SPEC.md` P17, R29 and R30,
`core/autonomy.md`, four fallbacks and `tests/test_one_approval.py` carry it.

Limits: text only, checked by a wording test and few runs. Not run: large work,
small work with high risk, `ev6` and interactive sessions. Check `ev6` before
the next evaluation: it may now stop at the plan.
