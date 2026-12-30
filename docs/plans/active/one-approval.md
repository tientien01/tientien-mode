# Execution Plan: one approval for medium work (D34)

Date: 2026-12-30

## Status

Waiting for Gate 1: the wording below changes the authority.

## Outcome

A medium change asks for approval once, before the first code edit, on every
host. Small, low-risk work still asks for none. Large work is unchanged.

## Context

- D34 in [`known-defects.md`](known-defects.md): the same feature asked three
  times on Codex and never on Claude Code
  ([runs](../backlog/codex-acceptance.md#the-same-scenarios-on-claude-code-2026-12-30)).
- This takes the "one approval" half of AU36 out of the
  [roadmap](improvement-roadmap.md). The shorter router stays there.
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

- [ ] T001 After Gate 1: `SPEC.md` P17, R29, R30, decision log.
- [ ] T002 [US1] A test, seen to fail: the clarify, specify and plan fallbacks
  and `autonomy.md` agree on where medium work waits.
- [ ] T003 [US1] Items 4 to 7 above, CHANGELOG.
- [ ] T004 [US1] [US2] Live runs, below. Close D34 if they pass.
- [ ] T005 `bash scripts/check.sh`.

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
- 2026-12-30 (auto): large work keeps its three approvals; the question was
  about medium work only.

## Needs your input

- [ ] 2026-12-30 — Gate 1: the wording above and the live runs of T004.
  Recommend yes. Blocks: T001 onward.

## Progress

- [x] 2026-12-30: every place that asks for an approval listed, wording drafted.
- [ ] Next: Gate 1, then T001.
