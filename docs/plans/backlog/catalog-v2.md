# Execution Plan: catalog v2 — no fixed pack, cards, evidence per candidate

Date: 2026-12-19

## Status

Blocked — first half merged in PR #16. The second half needs an eval
arm that actually loads a brick and the decisions listed in Progress.
Host observations can be collected independently. CV1, CV9–CV12 stand on
their own; CV2–CV8 follow decision
[0001](../../decisions/0001-catalog-role.md) (option B, chosen by the
user on 2026-12-19). Touches `SPEC.md` (P18, R10, R31, R32, R33), the catalog,
`playbooks/plugins.md`, `playbooks/recommend.md`, `core/triggers.md` and
new scripts, so Gate 1 when it opens. Size: large.

## Outcome

tientien-mode depends on no particular pack. On each user's machine it
knows what the installed skills do and risk (cards), uses the best
combination the evidence supports, falls back to its own playbooks where
nothing serves, says what would serve better (P18), and notices when a
skill or a whole plugin does worse than the fallback.

- CV1. A fallback reply names what would serve the phase better (P18 as
  written); R33's stale note corrected.
- CV2. `tt_resolve.sh` prints the resolved candidate per capability for
  the profile and host, with the reason each other candidate was
  dropped; the first reply quotes it; the agent no longer reads the
  whole catalog.
- CV3. Pack cards generated on the user's machine for every workflow-like
  skill, with a side-effect scan, stored with the plugin version or hash,
  approved by the user.
- CV4. Users extend the catalog: `.tientien/catalog.local.yaml`, same
  schema, merged after the shipped one; the shipped catalog split per
  brick.
- CV5. A phase-run outcome log and a scorer that compare each candidate,
  and each plugin, with the fallback; an action ladder from watch to
  demote, every change on the user's yes.
- CV6. Combination evals (v0.5): replay A/B of whole phase chains, not
  one phase at a time.
- CV7. Gap suggestions come from cards and evidence, not from an
  author-only allowlist (R32 change).
- CV8. Codex candidates with verified host support and acceptance evidence.
- CV9. ECC pinned (`repository`, `commit`, `install`, `adds`); a dev
  script compares pins and skill names with upstream.
  - CV10. `when: {risk: ...}` to bound `runs: all` review. Moved
  2026-12-19 (user) to `size-tier-v2.md` Z5, which gates every brick
  by size and risk, not only review.
- CV11. Empty capabilities filled where an installed pack fits (`audit`,
  `explain`, stack reviewers beyond five languages).
- CV12. `docs/map-a-pack.md` gets a filled example block; long flow-style
  lines become block style.

## Context

- Decision record: `docs/decisions/0001-catalog-role.md` (context,
  options A/B/C, drivers, prior art).
- Authority: `SPEC.md` P3, P4, P12, P14, P15, P18, P20, R9, R10, R18,
  R20, R31, R32, R33, R54.
- Findings of 2026-12-18/19 (measured): catalog 252 lines, 13,882 bytes,
  all candidates `hosts: [claude-code]`; with `bricks: [ecc]`, 11
  capabilities resolve to ECC and 8 run on fallback (specify, tasks,
  analyze, debug, finish, explain, audit, operate); this repo's profile
  has no `stack`, so `ecc:python-reviewer` never resolves; Superpowers
  pinned at 7.0.2, latest v7.1.0; spec-kit pin v1.5.1 is current;
  `plugins.md` step 3 already maps unknown plugins to `overrides`;
  `recommend.md` runs only when asked.
- Related plans: `harness-improvement-v2.md` (HI1 transcript metrics, HI7
  waste detectors: CV5 reuses them), `v0.5-evals-backlog.md` (E1–E3
  method: CV6), `profile-v2.md` (PV2 local layer: CV4 follows the same
  pattern), `modes-v2.md` (risk tiers: CV10).

## Spec

- **CV1 — enforce P18.** Router rule: when a phase runs on its fallback
  and a card or catalog candidate exists for it on this host, the reply
  names it in one line; `core/triggers.md` row so `declined.md` stops
  repeats. R33's "W3, W5, W6, W7 have none" corrected (SPEC edit after
  the user's yes).
- **CV2 — `tt_resolve.sh`.** POSIX `sh` over the catalog (and CV4's local
  file, CV3's cards): input profile and host; output one line per
  capability: served by, or fallback, plus the dropped candidates and
  why (`brick not in bricks`, `host`, `when.stack`, `not in session`
  when the host adapter can list skills). Tests with fixture profiles.
- **CV3 — pack cards.** Card per skill: id, plugin and version or content
  hash, kind, model-invocable (`disable-model-invocation`), phases it may
  serve (proposed), gates it keeps (read), side effects from a scan:
  `git commit`, `git push`, `gh pr`, `merge`, SessionStart or other
  hooks, network hosts, another vendor's model, files it writes outside
  the profile's folders. Scan is `grep`, so a person approves each card
  (P14: scan results `measured`, phase fit `inferred`). Stored under
  `.tientien/cards/` (Q2); regenerated when the version or hash changes;
  shipped catalog entries become reviewed cards.
- **CV4 — local catalog and split.** `.tientien/catalog.local.yaml`,
  checked by `tt_check.sh` with the same rules; `catalog/bricks/<name>.yaml`
  per brick so only installed bricks are read.
- **CV5 — evaluate skills and plugins in use (the user's question,
  2026-12-19).**
  - Unit: one phase run. The agent appends one line when a phase ends
    (text rule, R54-friendly TSV):
    `date  task  work_type  size  risk  phase  served_by  outcome...`
    where `served_by` is `<brick>:<use>` or `fallback`.
  - Signals per run, cheapest first:
    1. Direction: the phase's fallback `## Done check` applied to the
       candidate's output too (a spec without acceptance scenarios, a
       plan without tasks fails it). This is the "not going the right
       way" signal and needs no baseline.
    2. Contract: commits outside Gate 2, a push, edits to protected
       tests, files written outside the profile's folders (git log and
       diff, `tt_guard`). One violation is enough to flag.
    3. Done command: green on the first run or not; failing runs before
       green.
    4. Rework: friction lines tied to the phase; reverts of its commits
       (`git log --grep=Revert`); later W4 bugs traced to its commits.
    5. Cost: turns, tool calls, tokens, wall time from the transcript
       (HI1, HI7 of `harness-improvement-v2.md`).
    6. Human interventions: corrections and re-asks in the phase.
  - Scorer `tt_score.sh`: per `served_by` and per plugin, grouped by
    work type and size; compared with `fallback` in the same group;
    below a minimum count (start: 5 runs each side) it reports "not
    enough data", never a verdict (P14).
  - Baseline data: a pack that always serves a phase leaves no fallback
    runs. Each phase run uses one side only, chosen at the phase's start
    and never switched mid-phase. Three ways, all off by default:
    1. Baseline sampling (opt-in in the profile, for example
       `baseline_every: 10`): when a phase has fewer than the minimum
       fallback runs, every Nth low or medium risk run of it uses the
       fallback instead of the candidate, said in the first reply. Never
       on high risk. Costs about nothing: it replaces a run, it does not
       add one.
    2. Shadow mode (opt-in, read-only phases only: review, explore,
       audit): on a sampled run, the fallback runs beside the candidate;
       its output is logged and not shown or used (for example findings
       only one side found). Never every run: it doubles that run's cost.
       Never for writing phases: two sides would edit the same files.
    3. Replay, to confirm before a demote or a removal is proposed: only
       when the scorer has flagged the candidate and the user says yes
       to a stated token estimate. Steps: pick finished tasks the
       candidate served; recreate each one's base commit in its own
       worktree; run the same request with the candidate and with the
       fallback; score every run the same way (done command, the phase's
       Done check, contract, tokens and turns); report; remove the
       worktrees. Limits set by the user on 2026-12-19:
       - only small, cheap tasks: size tier small, and the original run's
         recorded cost under a cap shown to the user (start: the median
         phase-run cost of the project);
       - k = 2 runs per arm (not 3); results as counts ("2 of 2 vs 0 of
         2"); a split result (1 of 2 on either side) is "no verdict",
         never a demote.
  - Action ladder, each step a suggestion (P12, R20, `declined.md`):
    watch → flag in one line → propose demoting it behind the fallback
    (`overrides`) → after a replay confirms, propose removing the brick;
    the same ladder promotes a candidate that beats the fallback.
  - Privacy: the log holds counts and ids, never transcript text.
  - Cost rules (user, 2026-12-19: no tokens spent without need):
    1. Mechanical work runs in `sh` scripts and hooks; the model sees a
       one-line result. The phase-run line is written by a hook from a
       marker in the plan's Progress line, which the agent updates
       anyway.
    2. No extra turn for measuring: any check the model does rides in a
       tool call it already makes when the phase ends.
    3. The costly parts (shadow, replay) run only on evidence and the
       user's yes; replay states its token estimate first.
    4. The evaluator measures itself: its overhead per session (E3
       method); above a threshold (to set from data, start 2% of the
       session's tokens) it suggests turning itself down.
    5. Below the minimum runs per side, nothing is compared and nothing
       is replayed.
  - The Done check read for a candidate's output is only the fallback's
    `## Done check` section, checked in the turn that ends the phase:
    the one always-on model cost (inferred: a few hundred tokens).
- **CV6 — combination evals.** v0.5 scenarios run whole chains
  (clarify → plan → implement → review) per combination, k ≥ 3, against
  the all-fallback chain; hand-offs between packs are where a greedy
  per-phase choice fails.
- **CV7 — R32 change.** Suggestions from cards and evidence; the shipped
  allowlist stays as reviewed cards with pinned commits, not the only
  source; still never installed by the agent.
- **CV8 — Codex.** Use the [Codex checklist](../completed/codex-acceptance.md)
  to verify actual availability and invocation for ECC, Superpowers and
  Spec Kit before proposing mappings. Keep pstack as AU32's unmapped
  test case per the roadmap. No automatic catalog entry.
- **CV9 — pins.** ECC gets the four R32 fields; `scripts/upstream_check.py`
  (dev tooling, this repo only) compares pins, latest releases and skill
  names with upstream via `gh api`.
- **CV10 — `when.risk`.** Review candidates gated by risk tier so a
  docs-only diff does not start four reviewers.
- **CV11 — fill capabilities** with mapped candidates where cards show a
  fit, through `map-a-pack.md`.
- **CV12 — docs.** Example block in `map-a-pack.md`; block-style YAML.

Rejected:
- Discovery only (option C of 0001): loses gates and side effects.
- Ranking by stars or popularity: not evidence on the user's project.

## Plan

- Principles check before design: P12 and R20 kept (every combination
  change is a suggestion). P14 kept (scorer says "not enough data"). R54
  kept (`tt_resolve.sh`, `tt_score.sh`, the card scan are `sh`; the
  upstream check is dev tooling in `scripts/`). R31 kept (plugin text is
  data; cards need the user's yes). P4 kept (cards flag competing
  routers; ours wins).
- After T004, use the holds in Progress. CV8 observations need no card
  scanner or scoring system. The proposals below remain subject to review.

## Tasks

- [x] T001 Branch; Gate 1 with the `SPEC.md` wording for R10, R31, R32,
  P18, R33 (decision 0001 = B, logged 2026-12-19).
- [x] T002 CV1: router line, triggers row, SPEC R33 fix after the yes;
  test that a fallback reply names a candidate when one exists.
- [x] T003 CV2: `tt_resolve.sh` with fixture tests (only ECC; ECC and
  spec-kit; none; missing `stack`).
- [x] T004 CV9, CV12 (CV10 done in `size-tier-v2.md` Z5).
- [ ] T005 CV3: card format, scan script, approval step in `plugins.md`;
  positive and negative scan tests (a skill with `git push`, one
  without).
- [ ] T006 CV4: local catalog merge and per-brick split; `tt_check.sh`.
- [ ] T007 CV5: phase-run log rule, `tt_score.sh`, ladder rows in
  `triggers.md`; tests with a seeded candidate that fails its Done check.
- [ ] T008 CV6–CV8, CV11 using the roadmap experiments and host evidence.
- [ ] T009 `bash scripts/check.sh`; CHANGELOG; `GLOSSARY.md` lines (card,
  phase run, baseline sampling).

## Risks And Recovery

- Small numbers: one project gives few runs per phase; the scorer stays
  silent below the minimum and labels every result.
- Confounding: packs may get harder tasks; grouping by work type and
  size, and baseline sampling, reduce it; replay settles it.
- Goodhart: a candidate that passes the Done check by gaming it; the
  check stays the phase's contract and replay compares real outcomes.
- Cost: cards once per version; replay only when flagged, on small
  tasks, k = 2; sampling and shadow opt-in.
- k = 2 shows little spread: a split result gives no verdict, so a
  noisy candidate stays where it is rather than being demoted on luck.
- A scan misses a side effect: the user approves each card; gates still
  apply at run time (Gate 2, `tt_guard`).

## Unknowns

- U1: can every host list installed skills with their files? Claude
  Code yes (`claude plugin list`, cache folders); Codex per its adapter.
- U2: is 5 runs per side a useful minimum? Decide from the first dogfood
  data.
- U3: how often does a phase's Done check reject a brick's output today?
  Measure before CV5 thresholds.

## Decisions

- 2026-12-22 (auto): CV12's block-style YAML is dropped: `tt_resolve.sh`
  (awk, R54) reads one candidate per line, so candidates stay flow-style
  on one line; `map-a-pack.md` says so. Reverse by teaching the resolver
  block style first.
- 2026-12-22 (auto): ECC pinned at the installed commit 4adeee6 (main,
  2026-11-20), not the v2.2.3 tag, which it is 2132 commits past
  (measured with `gh api`): the evals ran on that commit.
- 2026-12-22 (user): Gate 1 for the first half. SPEC wording: R33's
  last sentence becomes "Every capability has its fallback file
  (`doctor.py`)."; R10 gains `after: <capability>` (resolves only once
  that phase ran for the task; before, the next candidate or the
  fallback serves), `covers: [<capability>…]` (phases its output also
  serves, skipped after it runs, Progress names who served them) and
  `scripts/tt_resolve.sh` (prints the resolution and why each other
  candidate was dropped; the first reply quotes it); P18's Enforced by
  names `tt_resolve.sh`. Each lands with the step that builds it.

- 2026-12-19 (user): record decision 0001 (proposed) and this plan,
  including CV5 (evaluate skills and plugins in use against the fallback);
  not started.
- 2026-12-19 (user): CV5 keeps the five cost rules and adds shadow mode
  (sampled, read-only phases, off by default). Replay only on small,
  cheap tasks with k = 2 per arm; a split result is no verdict. Differs
  from HI3 in `harness-improvement-v2.md` (k ≥ 3 for harness changes): a
  replay here only confirms a flag the scorer already raised.

## Needs your input

- [x] 2026-12-19 — Q1: decision 0001: A, B or C? Answered 2026-12-19
  (user): B, three evidence layers.
- [x] 2026-12-19 — Q2: cards and the phase-run log committed (shared by
  the team) or personal (gitignored)? Recommend cards committed (the team
  approves once), log personal by default with an opt-in to share.
  Blocks: T005, T007.
  Answered 2026-12-22 (user): as recommended: cards committed, the
  phase-run log personal (gitignored) with an opt-in to share.
- [x] 2026-12-19 — Q3: baseline sampling on by default? Answered
  2026-12-19 (user): off by default, like shadow mode; offered when the
  scorer has no fallback runs for a phase.

## Progress

- [x] Gate 1 (user, 2026-12-22): first-half wording approved ("ok
  duyệt wording"); branch `feat/catalog-v2`.
- [x] First half on `feat/catalog-v2` (2026-12-22), `bash scripts/check.sh`
  green after each step (local): CV1 06c5920, CV2 a376064, AU6 and AU9
  18bbd99, CV9 and CV12 97fdea9. `tt_resolve.sh` output for this repo's
  profile: 2,350 bytes against 13,946 for the catalog (measured).
- [x] First half merged 2026-12-22: PR #16, CI on `main` green (run
  51011836832, measured with `gh run list`).
- [x] Audit of 2026-12-27: proposes dropping CV3's cards and CV5's
  scoring (Q-Q), and replacing CV4 with AU32 and CV7 with AU34 of
  [`improvement-roadmap.md`](../completed/roadmap-2026-12.md). Nothing is
  dropped until the user answers.
- [ ] Next: review the brick arm when available. AU40 alone has no brick.
  Q-Q gates T005/T007. Reconcile T006 with AU32 (Q-O) and CV7 with AU34
  (Q-R) before building either. CV6 shares AU41's comparison (Q-P).
  Reuse H0 results for CV8. Reassess CV11 if Q-Q removes cards.

## Validation

- Focused proof: `tt_resolve.sh`, card scan and `tt_score.sh` tests
  (positive and negative).
- End-to-end proof: decision 0001's Confirmation section.
- Done command: `bash scripts/check.sh`.

## Result

Written before the plan moves to the completed folder.
