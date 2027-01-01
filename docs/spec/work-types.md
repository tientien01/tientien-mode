# Work types and evidence

Part of section 6 of [`SPEC.md`](../../SPEC.md), the product authority
for this repo; requirement IDs never change and section numbers stay as
they were before the split (R51 step 4).

## 6.13 Work types and evidence contracts

Playbooks are not written per user story or per domain (162 stories would
mean 162 playbooks, most duplicating installed plugins). They are written
per **work type**: what output the developer wants and what evidence
proves it. Domain knowledge (Docker, SQL, React, ...) stays with the
host's skills and installed bricks (P20).

- R47. **Work types.** The router classifies every task into one work
  type, or a chain of them (W4 → W1: investigate, then fix), before it
  picks phases and bricks. Each type has a phase chain, an evidence
  contract and a gate. The table of types W1–W8 (what the developer wants, phase chain, done
  evidence, what is not evidence, gate) lives in
  [`work-types.md`](../../skills/tientien-mode/references/work-types.md#types),
  which is the authority for it; this file keeps the ids. W1 and W8 commit
  through Gate 2 (R8); every gate follows R6.

  Group P of the story map (AI-assisted work) is not a type: its stories
  are the gates every type passes through (interview, plan, autonomy,
  verify, report, resume).
- R48. **Evidence in the report.** A task's final report ends with
  "Done evidence": each item its type requires, labelled (P14). A missing
  item makes the status "not done: <gap>", never "done". A chain reports
  the evidence of every type in it.
- R59. **Tests, numbers and documents earn their place.** A new test can fail
  for a fault someone would notice; one that guards nothing any more is
  proposed for removal, never removed silently. A reported number says how
  hard and how real its case was. A document names its reader.
- R61. **Work, plans and claims can be questioned.** `challenge-plan` tests
  what a plan takes for granted before the yes. `review-work` holds finished
  work of any kind against what was asked, and says accept, fix first or
  cannot be judged. `fact-check` follows a statement to its source. All give
  proof for each finding, say what they could not check, and change nothing
  before a yes. `red-team` attacks the person's own product in a safe place,
  after a yes, and offers each failure as a test. `recover-task` sorts work
  that went wrong into keep, redo and undo, and waits for the person's
  choice. `postmortem` finds what let a failure through. `capture-knowledge`
  keeps what was learned, by topic. `evaluate-skill` measures a skill against
  its absence, when the person asks.
- R62. **Work is held against the standard of its field.** When work is hard
  to undo, costs money, holds data that matters or is used by others, the
  points it has to meet come from official documents, fit its size, and are
  shown before the work. The report says for each: met, not met or not
  checked, with proof. Every shortcut is named, whatever the size. A way
  back counts as working only when it was tried.
- R49. **Coverage matrix.** The developer user-story map (US-001–US-162,
  groups A–P, supplied by the user 2026-12-10, kept verbatim in
  `docs/user-stories.md`) traces to work types below. It is the scenario
  source for the evals. A story whose type has no fallback file, or no
  situation, is a coverage gap. Status: ✔ served today, ◐ partly or only
  in this SPEC, ✗ not served.

| Group | Stories | Type | Situation | Status | Gaps |
|---|---|---|---|---|---|
| A Project setup | US-001–010 | W3 → W1; US-010 W6 | S1 | ◐ | Docker, CI, hooks left to domain skills |
| B Codebase understanding | US-011–022 | W2; US-022 W6 | S2, S7, S13 | ◐ | Impact analysis (US-020), decision lookup (US-021) have no step |
| C Requirements, planning | US-023–032 | W1 clarify/specify/plan/tasks; US-028 W3 | S1, S4, S5 | ◐ | No estimate step (US-028) |
| D Architecture | US-033–043 | W3 | S15 | ◐ | Route and `fallbacks/decide` exist; not yet accepted (B5) |
| E Feature work | US-044–054 | W1 | S4, S5 | ✔ | — |
| F Debugging | US-055–065 | W4 → W1 | S3, S16 | ◐ | Flaky tests, incidents, memory leaks have no step; production access unstated |
| G Testing | US-066–075 | W1 (tests only); US-071, US-074 W5 | S21 | ◐ | S21 routes to W1 preserving, tests only; not yet accepted |
| H Review, refactor | US-076–085 | W5; refactor W1 (preserving) | S6, S8, S17 | ✔ | Breaking-change detection (US-084) not explicit |
| I Documentation | US-086–094 | W6; US-092–093 W2 | S18 | ◐ | `fallbacks/document` checks docs against code; not yet accepted (B5) |
| J Git, collaboration | US-095–103 | W1 finish; US-101 W2; US-102 W4; US-103 team mode | — | ◐ | Merge conflicts, branch sync, bisect have no step |
| K DevOps | US-104–113 | W7 | S19 | ◐ | `fallbacks/operate`: plan, dry run, HALT, observe, rollback; not yet accepted (B5) |
| L Security | US-114–122 | W5; US-120 W3; US-121 W7 | S17 | ◐ | Security review runs only beside a diff; no audit route |
| M Performance | US-123–131 | W8; US-128 W4 | S9 | ✔ | Load testing left to domain skills |
| N Migration | US-132–140 | W1 (preserving) + compat; US-135 W7 | S20 | ◐ | S20 and a compatibility step in `fallbacks/implement`; not yet accepted |
| O Learning | US-141–149 | W2; US-144 W3; US-146–148 W1 | S7 | ◐ | Comparing technologies, translating code have no step |
| P AI-assisted | US-150–162 | gates of every type | all | ◐ | US-161: push/PR/merge stop is text only (`tt_guard.sh` does not check it); US-159: drift detected only by "two failed fixes" |
