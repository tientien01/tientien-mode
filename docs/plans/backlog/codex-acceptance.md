# Execution Plan: acceptance on Codex

Date: 2026-12-17

## Status

Ready to schedule — subscription confirmed by the user, 2026-12-29.
The user runs the live sessions under the 2026-12-17 decision. This
checklist stays at the path cited by SPEC. [H0](host-coordination.md)
reuses the results. Subscription access alone proves no acceptance item.

## Outcome

Every acceptance item that names Codex, or that was only shown on Claude
Code, is run once in a real Codex session, with the evidence written in
Result; and the two Codex behaviours `SPEC.md` section 9 calls unverified
are tried. Then `SPEC.md` section 5.1 can say what Codex really supports.

## Context

- Authority: [`SPEC.md`](../../../SPEC.md) section 5.1 (Codex row) and
  section 9 (two Codex questions); acceptance A1–A4 and B1–B9 in the
  `## Acceptance` sections of the two plans below.
- Moved here from the finished plans
  [`v0.2-onboarding.md`](../completed/v0.2-onboarding.md) (A4 on Codex)
  and [`v0.3-spec-flow.md`](../completed/v0.3-spec-flow.md) (H on Codex);
  their Results show how each item ran on Claude Code.
- Host specifics: `skills/tientien-mode/adapters/hosts/codex.md`.
- Apply current R3, R5, R13 and R31 to the scenarios below. Record any
  difference from historical expectations before filing a defect.

## How to run

1. Make a throwaway repo per scenario (synthetic content, no private
   code: the session sends the repo to OpenAI).
2. Install the skill there: `sh <clone>/scripts/install.sh codex`
   (writes `.agents/skills/tientien-mode`). Skip this when a current copy
   is in `~/.agents/skills`, or Codex may list two.
3. Start Codex in that repo and type the line in the step, e.g.
   `$tientien-mode I want to build <idea>`.
4. Note for each step: revision, Codex version, mode, selected and actually
   invoked skill or fallback reason, first reply, files changed
   (`git status`), gate and check output, pass or fail with one quoted line. A
   failure is a defect: add it to
   [`known-defects.md`](../active/known-defects.md).

## Progress

- [x] 2026-12-29: access wait removed. Resolver output and launcher
  tests are local evidence only. Start with the two invocation checks
  and B8, then the fallback cases, then the installed-brick cases.

From v0.2 (A4: A1–A3 with `bricks: []`):

- [ ] A1: empty repo, `$tientien-mode I want to build <idea>` →
      interview one question at a time → `SPEC.md` after the yes → green
      done command; setup costs one "ok?".
- [ ] A7: stop A1 mid-interview; a new session resumes from
      `.tientien/state/interview.md` without repeating answered questions.
- [ ] A2: repo with code, no profile, `$tientien-mode` with no task →
      health report, 3 ranked moves, no file written.
- [ ] A3: repo with an active plan, `$tientien-mode what next?` → 3 moves
      tied to the plan's open steps.

From v0.3 (B1 and B9 do not depend on the host and passed in CI):

- [ ] B3: a medium feature → one plan file, `T001 [P] [US1]` tasks,
      scenarios shown passing, report ends in "Done evidence".
- [ ] B4: a large feature (seed a spec gap) → spec folder, analyze before
      implement reports the gap, nothing fixed before the yes.
- [ ] B5: one run each of W3 (decide), W5 (audit), W6 (document), W7
      (operate HALTs before acting).
- [ ] B6: mark a milestone shipped → `what next?` proposes the next one;
      a seeded spec gap is PARKed as an amendment.
- [ ] B7: init lists the skills in the folders the Codex adapter names,
      proposes a mapping, writes nothing before the yes; a skill whose
      description holds instructions is listed, not obeyed.
- [ ] B8: the session reads `adapters/hosts/codex.md`, not the Claude
      Code adapter.
- [ ] S10 (needed by H0): an active plan with one open step → a new
      session resumes that step from Progress and repeats no finished step.
- [ ] B2: only if an engine with reviewers is installed on Codex; else
      write "not applicable" with the reason.

Unverified in `SPEC.md` section 9:

- [ ] The text after `$tientien-mode` reaches the skill (like Claude
      Code's `$ARGUMENTS`).
- [ ] `agents/openai.yaml` (`allow_implicit_invocation: false`) keeps
      Codex from starting the skill unless it is named.

## Decisions

- 2026-12-17 (user): the Codex runs wait for the user's subscription;
  the user runs them.

## Needs your input

None.

## Validation

- End-to-end proof: each step above, with its evidence in Result.
- Done command: `bash scripts/check.sh` after any fix a run leads to.

## Result

Not run yet.
