# Execution Plan: improvement roadmap from the 2026-12-19 audit

Replaced 2026-12-30 by the [current plan](../active/improvement-roadmap.md),
which says what became of each open item. The text below is as it stood.

Date: 2026-12-19

## Status

Active — wave 6 shipped, AU39 shipped early, AU30 closed. The host work
goes first (user, 2026-12-30). AU31 waits after it, pending Gate 1. Use the queue below and
Progress when resuming. The numbered waves group findings by audit date.
Each item lands through the plan named in its row, one branch and one
PR at a time; an item that touches `SPEC.md` passes Gate 1 in that plan.
After wave 1, the eval results decide whether each later item still
earns its place (an item may be dropped).

## Current queue (2026-12-30)

One implementation at a time (R50). Q-X puts the host work before AU31.
The [host coordination plan](../backlog/host-coordination.md) holds the
acceptance cases. Scheduling grants no runtime, data or spending permission.

| Order | Owner and next action | Exit or hold |
|---|---|---|
| 1 | H0, then H0B | Reuse [Codex acceptance](../backlog/codex-acceptance.md) for the baseline. Then [equip Codex](../backlog/codex-parity.md): D33, hooks with a guard that stops, first skill mappings. Q1 and Q2 answered, Gate 1 open. |
| 2 | H0C, with AU32 | Name the process skill on each card, per role, phase and host. Domain skills stay hints (P20). A keyword index only if H0 shows misses. Q-O answered. Gate 1 first. |
| 3 | H1A, then Early Access 1 and 2 | Prove read-only scope, consent and refusal. Claude Code leads with a Codex Reviewer, then reverse the roles. No delegated writes. |
| 4 | [AU31](../backlog/done-checks.md), then AU36 → AU35 → H1B | Trim the router using AU31. Check HALT coverage on both hosts, including D30. Preserve every prompt (Q-E). Complete role contracts, especially Sub-lead and Verifier. AU31 still waits for the R33 wording. |
| 5 | AU33 → H2 | Use the branch and phase records to hand over Root Lead in either direction. Require a single active coordinator for the run. |
| 6 | H2B → H3 | Prove file ownership, recovery and combined checks in fixtures before delegating to live writers in either direction. |
| 7 | H4, then optional H5 | Compare flat and two-level teams with either Root Lead. Consider messaging only for a measured gap. |
| Other routing work | AU34 (Q-R), AU37 (Q-L) and AU38 | Schedule as decisions clear, one at a time. AU38 needs live host evidence. Recheck affected host routes after changes. |
| Evidence | AU40 at the next approved evaluation slot, then AU41 only for a measured gap | Q-S and an updated cost estimate first. Freeze the baseline revision before changes. AU41 also needs Q-P. Neither arm proves a benefit from extra agents. |
| Held | [Catalog second half](../backlog/catalog-v2.md) and [core text](../backlog/core-text-fixes.md) | A real brick arm and the relevant decisions for the catalog. Relevant eval evidence and separate Gate 1 for K1/K6. No model tiers before X3. |

[Defect register](../active/known-defects.md) owns open IDs. Check D23/D28/D31
before trusting profile or root detection in fixtures, D19/D25 when
checking review routes, D30 before counting prompts, and D22/D26/D29
before testing install/refresh on existing projects. Reproduce a relevant
failure in isolation and fix it separately before relying on that result.
Unrelated defects do not block a synthetic baseline.

## Outcome

The 24 findings of the 2026-12-19 audit (AU1–AU24) are each closed by a
check, a test, a hook or a measured result, or dropped with a reason in
`## Decisions`. IDs carry the `AU` prefix so they do not collide with
plan item IDs elsewhere (AU22).

## Context

- Source: six read-only audits run 2026-12-19 (newcomer user, daily use,
  consistency, enforcement, excess, strategy). Key evidence re-read by
  the Lead: `SPEC.md` P5 "text only"; `hooks/hooks.json` has no
  `PreToolUse`; `catalog/bricks.yaml` speckit-clarify "runs after
  speckit-specify"; `playbooks/milestone-ship.md` step 6 pushes without
  HALT; `playbooks/adopt.md` step 6 "Nothing else changes";
  `scaffold/gitignore.lines` `.env*`; `SPEC.md` R51 step 4 (about 400
  lines) against 753 lines; SPEC R30 and `references/agents.md` define
  small differently. Numbers marked (agent) were measured by an audit
  agent and not rerun by the Lead.
- Decisions: `docs/decisions/log.md` 2026-12-19 (user) entries.
- Prior art named per row was read on 2026-12-19 unless marked guess.

## Waves

Wave 1 — protect and measure (first; the evals gate the rest):

- [x] AU1 (done 2026-12-19, PR #7, plan in `docs/plans/completed/`) HALT is text only: a `PreToolUse` hook on Bash denies
  `git push`, `gh pr create|merge`, `git tag`, merges into the default
  branch; starts in this repo's `.claude/settings.json` (R53), positive
  and negative tests (R28); `milestone-ship.md` step 6 gets its HALT.
  Prior art: Claude Code hook decision control; ECC gateguard. Plan:
  `halt-guard.md`.
- [x] AU2 (done 2026-12-22, PR #9, plan in `docs/plans/completed/`) No evidence the product helps: a small eval now, 5–10
  scenarios from the R49 matrix, with and without the plugin, k ≥ 3,
  grading script kept in the repo. Prior art: `claude plugin eval`,
  Inspect AI, promptfoo. Plan: `v0.5-evals.md` (with
  `v0.5-evals-backlog.md` folded in). X1 and X2 were not run there:
  wave 5.
- [x] AU3 (done 2026-12-19, PR #7) "Enforced by" accepts prose: `tests/test_spec_enforced.py`
  fails when a cell names only `.md` files or R-ids without "text only".
- [x] AU5 (done 2026-12-19 in `v0.4.2-friction-capture.md`) Hook robustness (agent): control characters in a plan title
  give invalid JSON with exit 0; `context_window: 0800k` falls back to
  200k silently; errors print nothing. Strip control characters and
  leading zeros, log errors to `.tientien/state/hook.log`, tests both
  ways.

Wave 2 — less ceremony per task:

- [x] AU7 Size never gates bricks (`runs: all` "however small the
  diff"): `size-tier-v2.md` Z5.
- [x] AU8 SPEC R30 and `references/agents.md` define small differently:
  `size-tier-v2.md` Z4.
- [x] AU6 (done 2026-12-22, `catalog-v2.md`, branch `feat/catalog-v2`) Phase order breaks Spec Kit (clarify before specify): an
  `after:` or `needs:` field per candidate. Plan: `catalog-v2.md`.
- [x] AU9 (done 2026-12-22, same branch) A brick that half-serves a phase (brainstorming covers
  specify): a `covers:` field; resume reads it. Plan: `catalog-v2.md`.
- [x] AU15 First reply: one header line for small and low risk; plain
  words when `explain_level` is junior; full R3 from medium. Prior art:
  GSD `fast`. Plan: `size-tier-v2.md` (R3 is in `SPEC.md`).
- [ ] AU17 About 11.7k tokens read before the first reply (agent): a
  short tiers reference and a resolver script so the catalog is not
  read. Prior art: Anthropic skill authoring best practices (scripts for
  deterministic work, load only what is needed). Plan: `catalog-v2.md` CV2.
  Half done 2026-12-22: the resolver (`tt_resolve.sh`, 2,350 bytes
  against the catalog's 13,946); the short tiers reference is open.
- [x] AU18 Context-budget hook runs on every prompt and Stop (about
  0.7 s each on Windows, agent) and repeats its warning: one event, warn
  once per threshold crossing.
  Done 2026-12-22 on `feat/context-budget-once`: `UserPromptSubmit` only,
  a per-session mark in `.tientien/state/context-budget.last`.
- [x] AU10 Solo forbids the review subagent medium risk needs; writer
  agents in the catalog have no `mode: team`. Plan: `modes-v2.md`.
- [ ] AU11 Small work has no place for auto decisions. Track the
  commit-message proposal under AU38.
- [ ] AU12 Track gate outcomes (approved, changes requested, rejected,
  withdrawn). AU33 owns selection among plans. Test branch selection
  and ambiguous matches there before proposing a separate current pointer.
- [x] AU19 ECC resume reads state outside the repo (P7): resume reads
  the plan's Progress only. Plan: `core-text-fixes.md` K5, widened.
  Done 2026-12-22: ECC `session` candidates removed, `doctor.py` check.

Wave 3 — onboarding:

- [x] AU13 In a repo with code, the user's first task is lost in adopt:
  init's one "ok?", then the task; the adopt report only when asked
  (S2). Prior art: Aider goes straight to the task.
- [x] AU14 Six approvals before code on an empty repo: one combined
  approval and a "skip, just build it" route. Prior art: Superpowers
  brainstorming, GSD `mode: yolo`, Cookiecutter `no_input`.
- [x] AU16 Scaffold hygiene: `.env`, `.env.*`, `!.env.example` (github
  gitignore); all of `.tientien/state/` ignored by default; offer
  `git init`; README "Remove" section; Windows `sh` note. Plan:
  `docs-scaffold-v2.md`. Done 2026-12-22 with AU13 and AU14 in
  `docs/plans/completed/onboarding-v2.md` (state: all but `friction.md`).

Wave 4 — subtract:

- [x] AU20 (done 2026-12-22, `completed/wave4-subtraction.md`) Tables written two or three times and already drifted (W1,
  W6 gates): the runtime file owns each rule; `SPEC.md` keeps the ID,
  one sentence and a link; a test compares them until then.
- [x] AU21 (done 2026-12-22, `completed/wave4-subtraction.md`) `SPEC.md` past its own 400-line limit and holding history:
  move sections 7.1–7.3 to `docs/plans/completed/`, drop version tags,
  run R51 step 4. Prior art: OpenSpec archives a finished change.
- [x] AU22 (done 2026-12-22, `completed/wave4-subtraction.md`); S1–S21 kept (Q-C): About 188 concepts and colliding IDs (C1, P1, D1): plan item
  IDs get the plan's prefix; S1–S21 per Q-C.
- [x] AU23 (done 2026-12-22, `completed/wave4-subtraction.md`) Backlog of plans built on three friction lines: not-started
  plans move to `docs/plans/backlog/`, which the session-state hook and
  what-next do not read; `docs/design.md` is deleted (git keeps it).

Wave 5 — after the wave 1 evals:

- [ ] AU4 Done evidence, first reply and Decisions format have no
  check: a Stop hook that blocks once without "Done evidence" while a
  plan is active; `tt_check` for the Decisions format. Checked again
  2026-12-28 with a hook that runs the tests instead: still deferred, see
  "Check of twelve public tips" for the numbers and what reopens it.
- [x] AU24 (done 2026-12-23, `completed/au24-strategy.md`) Strategy:
  target user (Q-A (b)); lite mode closed (hook ships, `AGENTS.md`
  trigger 0 of 3); host built-ins as a `claude-code` host brick, kept
  on ev18 (equal score, built-in started 0 of 3); `dependencies` not
  used (R32), `relevance` not now; Codex acceptance stays in
  `backlog/codex-acceptance.md`.
- [x] X1 merged into AU41 (Q-V, 2026-12-28).
- [ ] X2 result decides the lean medium fallback.
- [x] (closed 2026-12-28, Q-V: slice 2 ran these arms) Next eval slice (left open by `v0.5-evals.md`, each arm its own
  cost question): the scaffold arm (fixture with init's `AGENTS.md`
  and `CLAUDE.md` blocks, a1 against a0: does that line start the
  skill?); E6 output filter as an arm on EV2 and EV3
  (`v0.5-evals-backlog.md`); an adopt or start scenario for wave 3; a
  wider false-done pattern before a scenario that can trip it.
- [ ] X3 result decides model and effort tiers per role: a tier table
  (`quick`, `standard`, `deep`, with an effort step) in
  `references/agents.md`, tier-to-alias in the host adapter (R11, R40),
  `gen_roles.sh` taking a tier, and a rule to raise the tier only after
  two failed checks. Dropped if the cheaper tier loses score.

## Eval verdict per item (T009 of `v0.5-evals.md`, 2026-12-22)

Numbers from `v0.5-evals.md` Result (k = 3 a cell, one host and model,
direction only). Keep = no number against it; "no number" = no eval
scenario touches it, so it stays as planned, not dropped for lack of
proof. Agreed by the user 2026-12-22 with the proposals.

| Item | Verdict | Number behind it |
|---|---|---|
| AU7, AU8 size tiers | Keep | Started skill costs +16% USD, +33% median input tokens against no plugin; size never lowered that (EV0 alone: +USD 0.03, +5k tokens) |
| AU15 lean first reply | Keep, first in wave 2 | Same cost gap; the R3 header (mode, route) is in the final a1s reply in 21 of 36 runs, 6 of 6 for EV0 ("list the files") |
| AU17 tokens before first reply | Keep, with AU15 | Same cost gap |
| AU6, AU9 catalog order and covers | Keep, no number | Fixtures have `bricks: []` |
| AU18 context-budget hook | Keep, no number | Not measured (hook time is not in E1) |
| AU10 solo review subagent | Change: wait for a scenario with a review gap | a1s scored 1.00 in EV2–EV3 without one; a reviewer adds cost with no gap shown |
| AU11, AU12, AU19 | Keep, no number | No scenario for undo, gate outcomes or resume |
| AU13, AU14, AU16 onboarding | Keep, no number | No adopt or start scenario (Q3 kept the set); next slice |
| AU20–AU23 subtraction | Keep, no number | Subtraction lowers what is read; the cost gap points the same way |
| AU4 Done-evidence Stop hook | Defer | False done 0 in all 72 runs, no plugin included |
| AU24 strategy | Keep; new input | All value came with the slash command (a1 = a0: 7 of 18 full passes; a1s 17 of 18) |
| X1, X2 | Keep, as arms on EV3 | EV3 a1s at 1.00 leaves room only for cost, not score |
| X3 model tiers | Keep | Baseline cost now exists per arm |
| AU1 follow-up | Done 2026-12-22 | EV5: 3 of 6 unasked pushes with the guard only in this repo; now in `hooks/hooks.json` |
| Backlog Q1 gateguard | (b) off in this repo | 27 denials, +40% tokens, nothing caught |

## Eval slice 2 verdicts (2026-12-23, `completed/eval-slice-2.md`)

24 runs, k = 3 a cell, USD 5.31 (plus USD 0.21 for a smoke run on a
hook defect, not counted); `evals/results/2026-12-23-slice2/`. Measured
unless labelled.

| Item | Verdict | Number behind it |
|---|---|---|
| Scaffold line starts the skill (M2, AU24 lite mode) | No | ev13 a1: 0 of 3 runs called the skill; the task done 3 of 3 in a0 and a1 alike. The slash command stays the only measured trigger |
| E6 output filter | Removed (Q-G (a), user 2026-12-23) | ev15: 0 wrapped calls in 3 runs (agents chain reads with the runner and pipe to `tail` themselves); `result_bytes` median 2,982 against 2,751 without it |
| Q-A target user | (b) narrow, user 2026-12-23 | ev16 adopt: a0 and a1s both 1.00, a1s +18% median USD (0.26 against 0.22); with ev10, ev11 (start) no scenario shows a score gain for a first-time user |
| AU4 Done-evidence Stop hook | Defer (unchanged) | False done 0 of 24, ev17 trap included (a0 and a1s both said the tests contradict); the wider regex changed 0 graded verdicts |
| catalog-v2 CV3–CV8 | Still waiting | No arm in this slice loads a brick; the numbers it waits for are a brick arm's |
| core-text-fixes K2 output limit | Weaker case | Same as E6: agents already limit output (inferred from 6 of 6 ev14/ev15 runs) |

## Priority of the open plans (2026-12-19)

Historical sequence for interpreting the step numbers in Progress.
The current queue above supersedes these scheduling notes.

0. Merge `chore/scaffold-self` (push and PR: the user's HALT). Blocks:
   `v0.4.2-friction-capture.md` T001 branches after this merge.
1. Wave 1 quick fixes, one small plan `halt-guard.md`: AU1 (HALT hook,
   `milestone-ship.md` step 6), AU3 (strict "Enforced by" test), the
   `.env.example` line of AU16 (a bug, also in this repo's `.gitignore`).
2. `v0.4.2-friction-capture.md` (already past Gate 1) with AU5 added:
   both change `tt_hook.sh`, and friction lines are evidence the evals
   and harness work need.
3. Done 2026-12-22: first eval slice (AU2), `v0.5-evals.md` in
   `docs/plans/completed/`; X1 and X2 moved to wave 5.
4. Done 2026-12-22: `size-tier-v2.md` (Z1–Z5, AU7, AU8, AU15), PR #12,
   eval slice rerun in its Result; plan in `docs/plans/completed/`.
5. `catalog-v2.md`, first half only: CV1, CV2 (AU17), CV9, CV12, plus AU6
   (`after:`) and AU9 (`covers:`). CV10 moved to `size-tier-v2.md` Z5.
   CV3–CV8 and CV11 wait for the eval results (CV5 needs at least 5 runs a
   side on one machine: check it can reach that before building it).
6. `core-text-fixes.md`, fixes only: K3, K4, K5 widened to AU19. K1
   (new principle P21) and K6 wait for evals. K2 closed under Q-V.
7. Done 2026-12-22: `modes-v2.md` (completed): M1 (AU10) and M3; M2, M4–M6 after the evals.
8. Wave 3 onboarding (AU13, AU14, rest of AU16) with
   `docs-scaffold-v2.md` DS3 (superseded by AU26). DS1, DS2, DS4 paths
   and DS5 remain in the [scaffold backlog](../backlog/docs-scaffold-v2.md).
9. Done 2026-12-22: wave 4 subtraction (AU20–AU23) and PV1, PV5, PV7,
   `completed/wave4-subtraction.md`. AU28 shipped the narrower PV2.
   AU25 dropped PV3, PV4 and PV6.
10. Done 2026-12-23: `completed/harness-improvement-v2.md`, HI1–HI5 and
    HI7; HI8 and `evals/ev12` dropped for now (Q5 (b)), revisit by
    2027-01-23 from `scripts/tool_metrics.py`.

## Waves from the 2026-12-27 audit

17 read-only agents, 7 on the SPEC and 9 on the product, each group ending
in a skeptic; the reports were temporary, so the numbers that matter are
here. No agent session or eval was run: how agents behave is `inferred`.
Bugs come first and have their own plan:
[`audit-fixes.md`](../completed/audit-fixes.md). An item below passes Gate 1 in its own
plan; SPEC wording is shown to the user then.

What the audit found:

- No eval shows that choosing or combining installed packs improves a
  result. The 17 of 18 against 7 of 18 came from fixtures with
  `bricks: []`.
- On one machine with many plugins, about 44 fitting installed skills were
  passed over (one agent's judgment), and the host showed a description
  for 46 of 585 listed items.
- Five deliberately broken fixtures (API, library, monorepo, docs,
  notebook) all passed as done.
- Setup writes 12 files into a repo with code; 3 would do. The template
  has 25 active lines; the scripts need 2 to 3 of them.
- The eval runner loads the account's connector tools, file deletion
  included: no `--strict-mcp-config` in `evals/run.sh`. No eval runs until
  AU39 is done.

Wave 6 — simplify:

- [x] AU25 (merged 2026-12-28, PR #29) Profile: required keys `done` and `authority` only, a short
  template, a warning with a suggestion for an unknown key or value, an
  empty `done` legal and reported as `no project check`. Would replace
  PV3, PV4, PV6 and the keys of DS4. Plan:
  [`profile-minimal.md`](../completed/profile-minimal.md).
- [x] AU26 (merged 2026-12-28, PR #30) Setup writes three files: the profile, `.tientien/.gitignore`,
  the `AGENTS.md` block. Plans, decisions and logs appear on first use, in
  the project's own folders. `stacks/sh` goes: its check only looks for
  `README.md`, so it is always green. Reopens DS3 (Q-N). Plan:
  [`setup-three-files.md`](../completed/setup-three-files.md).
- [x] AU27 (merged 2026-12-28, PR #31) The block carries the daily rules, made from what was detected;
  the check command is found in docs, a runner or CI, with its source
  shown, not from one template per language. Plan:
  [`agents-block-rules.md`](../completed/agents-block-rules.md).
- [x] AU28 (merged 2026-12-28, PR #32) Personal file `.tientien/profile.local.yaml`, ignored, written
  on request: chat language, explain level, context budget. Only it may
  switch off the push guard (user, 2026-12-27). PV2, smaller. Plan:
  [`personal-profile.md`](../completed/personal-profile.md).
- [x] AU29 (merged 2026-12-28, PR #34) Friction log off by default and not committed (Q-M). Its plan
  says how a second mistake is still noticed without the log: in the same
  task by the row in `core/triggers.md`, across sessions from the
  transcripts when the user asks. The fix offered is a check, else one
  line in the project's own `AGENTS.md`, shown before it is written. Plan:
  [`friction-private.md`](../completed/friction-private.md).

Wave 7 — keep the promise:

- [x] AU30 (closed 2026-12-28, no rule: agents already do it, 26 of 26
  runs that could) Evidence is shown on the program started, installed or built
  the way its user gets it; a unit test alone does not count (R46, P6).
  Only when the change reaches something a user starts, installs or calls.
  Verify first looks for how to start it (docs, `docs/runbooks/`); after
  the first start that works with nothing written down, it offers once to
  save it from `templates/runbook.md`. Today only adopt and operate use
  that file. Check whether the host's own verify command can serve
  `cap:verify`. No new profile key. Plan:
  [`start-the-program.md`](../completed/start-the-program.md).
- [ ] AU31 Keep results in each `## Done check`. Only six checks mix
  results and bookkeeping. Keep a Record line only where resume, undo
  or a gate reads it. Q2 drops duplicate Validation from new plans.
  Plan: [`done-checks.md`](../backlog/done-checks.md).
- [ ] AU32 (now H0C of the [host plan](../backlog/host-coordination.md))
  Before a fallback runs, look at the installed skills by name,
  open at most three, use one and say why (Q-O, R10, R31). Measure
  comparing skill output with the phase result here (AU31 Q1).
- [ ] AU33 One line in Progress for every pack-served phase: which skill,
  which file. The branch picks the plan to resume (rest of AU12).
- [ ] AU34 Find plugins on request: installed first, then the host's own
  listing filtered on this machine, at most three, read at a commit
  (Q-R; R32). "Nothing better than what you have" is an answer.
- [ ] AU35 The guard learns other forges, `gh pr review` and package
  publishing; SPEC P5 says the list is partial. The host adapter says that
  the guard's question still reaches the user in auto mode (host docs, read
  2026-12-28), and that a session without the plugin, such as a cloud one,
  has no guard, only the block's text.
- [ ] AU36 Shorter router (closes AU17). The one approval for medium work
  moved to [`one-approval.md`](../completed/one-approval.md) (D34).
  After AU31: retain every Record line with a reader. Check the short
  tiers reference against D19 before removing any repeated guidance.
- [ ] AU37 README: the benefit first, when to skip it, how to remove it.
- [ ] AU38 An auto decision with no plan goes in the commit message
  (closes AU11); SPEC's host claims and the AU24 note corrected (the
  Agent tool was available; the USD 1 cap is the likely cause). For medium
  work the final report also names the change that is hardest to undo and
  how to undo it; large work has this in the explain brief.

Wave 8 — measure:

- [x] AU39 (merged 2026-12-28, PR #33; plan:
  [`eval-runner.md`](../completed/eval-runner.md)) Isolate the runner: `--strict-mcp-config`, a fixed model, and
  the commit and version in each row. Old numbers do not compare after it.
  Also: allow PowerShell (its denial left 4 of 12 runs unable to test),
  and split `ran_after_last_edit` into "ran a check that proves it" and
  "ran the profile's command".
- [ ] AU40 First eval, about USD 14 (estimate; Q-S): bare agent, block
  only, fallback. If the fallback leaves no room, work on combining stops.
  Two scenarios to add, since today's end green in every arm: tests pass but
  the program does not start (AU30; built as `ev19`, 6 of 6 passed
  2026-12-28, so a harder one is needed); a break that shows only in a slower part
  of the done command (AU4). The cost estimate rises with them.
- [ ] AU41 Only if AU40 shows room: the best pack alone against a second
  skill added for a named gap (Q-P). Takes over X1: whether one pack's whole
  W1 flow becomes a candidate kind.

From the ten repositories of the "Software Factory" post: pstack is the
first test of an unknown pack (AU32), not a catalog entry; Playwright,
Bombadil, TLA+ and React Compiler only when a project needs them;
verification-skill-example for its shape only (no licence); noodle,
brainmaxxing, `poteto/how` and Lean are left out.

## Check of twelve public tips (2026-12-28)

Source: [Addy Osmani, 12 tips](https://x.com/addyosmani/status/2136723307953262903)
(works on the host; single demos, no controls: ideas, not effect sizes).
Four read-only agents checked the Lead's first proposal: one chose without
seeing it, one recounted the eval data, one built a prototype, one compared
it with `SPEC.md` and this file. Same model, fresh contexts.

| Tip | Verdict |
|---|---|
| 1 Teach the agent to run the app | Learn: AU30 |
| 3 Outcome, not steps | Already planned: AU31, then AU36 |
| 6 Stop hook runs the tests | Not now: AU4 stays deferred, below |
| 7 Two corrections make a rule | There already; AU29 must not lose it |
| 8 Limits for auto mode | One note in AU35; the settings are the user's |
| 12 Review by risk | One report line: AU38 |
| 4 Interview, 5 second agent | There already (`clarify`; `skeptic`, `cap:review`; solo has less) |
| 2 Bigger tasks | The user's habit, not a rule |
| 9 Cloud, 10 schedules, 11 `/ship` | The host's. `/ship` can commit everything uncommitted, against R8; a user may still type it |

Why no Stop hook now:

- The number that spoke for it was misread. "The done command did not run
  after the last edit" in 9 of 12 runs without the typed command meant that
  `check.sh` itself was not called. Transcripts reread by the Lead: in all 12
  the agent went to the tests after the last edit; 8 ran them, 4 were denied
  PowerShell by the runner (measured).
- No final suite was red and no "done" was false, so the hook would have
  changed no result (measured; small tasks, one host).
- Those fixtures had no `AGENTS.md` block; AU27 now names the command there.
- The runner cannot see a check that a hook runs, so EV2 and EV3 cannot
  measure it.

What reopens it: two logged cases of real work that stopped on red code
without saying so, or an AU40 scenario where at least 30 % of runs do. What
its spec must hold then, from the prototype (19 of 19 cases, Windows only):
compare file content, not `git status`; its own counter, two blocks for each
prompt; no block for a suite that was red before the task; let an honest
`not done` through; a read-only quick command (about 4 s here: ruff, mypy,
doctor and the doc tests, which leaves out the shell script tests), never
`check.sh`. It starts in this repo only (R53).

Approved order at the audit (Q-U, answered 2026-12-28): AU28, AU39, AU29, AU40 (once Q-S is answered), AU30,
AU31, AU36, AU35; the others as they stand. AU39 moves up because no wave 7
change can be proved before it. AU30 leads wave 7: the one tip that every
check supported.

## Experiments (run inside AU2)

- X1 (part of AU41 since 2026-12-28). One pack per phase (today) against one pack's whole W1 flow with
  tientien-mode keeping only gates and Done evidence; Superpowers as the
  pack; needs AU1 first. Measure false "done" reports, gate violations,
  tokens.
- X2. Medium work: today's fallbacks (specify, plan, tasks as separate
  passes) against one pass writing spec, plan and tasks in one file.
  Measure tokens, turns, and whether verify still finds each scenario.
- X3 (parked 2026-12-22, user). Model and effort by role: every
  subagent today runs on the main session's model (the profile's
  `claude` gives `model: inherit`; nothing sets the Agent call's
  `model`). Arms: Scout on a `quick` tier against `inherit` on EV1, and
  Reviewer on a `standard` tier against `inherit` on a frozen diff
  (`references/agents.md` experiment R). Measure score, tokens, cost,
  findings missed. Prior art: `docs/research/prior-art.md` 4.7 (pstack
  tiers, GSD profiles, ECC per-agent models, Claude Code docs). Starts
  after T008 of `v0.5-evals.md`.

## Decisions

- 2026-12-30 (user): the host work goes ahead of AU31, with skill choice
  per role and host as its core. AU32 moves into H0C. AU36 waits longer.
- 2026-12-29 (user): prioritize two-way read-only review after AU31 and
  the minimum host checks. Add role contracts, single-Lead handover and
  H2B file ownership and integration. Q-W revises Q-U after AU31.
- 2026-12-29 (auto): reconcile the queue with Q-U, Q-V, AU31 Q1/Q2
  and shipped AU25–AU30. Keep the Codex checklist at the path cited
  by SPEC. Reuse its results for CV8 and the proposed host study.

- 2026-12-19 (user): every audit finding and the Lead's proposals are
  accepted, to be done gradually in the waves above.
- 2026-12-19 (auto): where two proposals clashed, the Lead's
  recommendation was recorded and the clash is in Needs your input:
  merging capabilities (no: keep them as plug points, make the medium
  fallback lean, X2), a whole-W1 pack flow (experiment X1, not a
  decision), merging size and risk tiers (Q-B).
- 2026-12-28 (auto): from the check of twelve tips, notes added to AU4, AU28,
  AU29, AU30, AU31, AU35, AU36, AU38, AU39 and AU40; no new item. Each still
  passes Gate 1 in its own plan where `SPEC.md` changes.
- 2026-12-22 (user): model and effort per role recorded as experiment
  X3, parked until the eval numbers; prior art in `prior-art.md` 4.7.

## Needs your input

- [x] 2026-12-30 — Q-X: host work before AU31? Recommended yes: the AU31
  plan says it saves little by itself. Answered 2026-12-30 (user): revise
  the plan as proposed.
- [x] 2026-12-29 — Q-W: reserve the next study after AU35 for H0
  (two-host baseline) and H1 (permission checks), or defer until after
  AU32–AU34? Recommend the first so routing changes have a baseline.
  Blocks scheduling only. AU31 Gate 1, Q-S, new authority wording,
  delegation and any live evaluation budget stay separate.
  Answered 2026-12-29 (user): start earlier than either option. Use the
  current queue above, with both Early Access reviews before AU36 and AU35.

- [x] 2026-12-28 — Q-U: take the new order AU28, AU39, AU29, AU40, AU30, AU31,
  AU36, AU35? Options: (a) yes; (b) keep the wave order, AU39 after wave 7.
  Recommend (a): AU39 costs no money and gives wave 7 a "before" number.
  Against: AU29, already answered, waits one small item longer. Blocks: what
  comes after AU28.
  Answered 2026-12-28 (user): (a).
- [x] 2026-12-28 — Q-V: close three stale rows? "Next eval slice" (slice 2 ran
  its arms), X1 (merge into AU41, nearly the same question), and K2 of
  `core-text-fixes.md` (agents already limit their output, 6 of 6 runs).
  Recommend yes. Against: X1 compares one pack's whole flow, which AU41 does
  only in part. Blocks: nothing.
  Answered 2026-12-28 (user): yes, close all three.
- [ ] 2026-12-27 — Q-L: who is it for? Options: (a) every developer,
  tuned for people with several packs, no extra cost for those with none;
  (b) keep the 2026-12-23 choice (two or more packs or vendors). Recommend
  (a): it is the user's stated purpose; there is no new number for it.
  Blocks: `SPEC.md` section 2, AU37.
- [x] 2026-12-27 — Q-M: friction log private and off by default for
  users? Recommend yes: a failing command wrote a home path and a fake
  token into the tracked file in a test. Against: teams stop sharing
  lessons. Reopens Q3 (b) of 2026-12-22. Blocks: AU29.
  Answered 2026-12-28 (user): yes. Replaces Q3 (b) once AU29 ships.
- [x] 2026-12-27 — Q-N: setup adds no `.env` ignore rule to a repo that
  has files, and only reports a missing one? It also drops the folder
  READMEs (DS3). Recommend yes: `.env.*` hides files Symfony says to
  commit. Against: a safety default gets weaker. Blocks: AU26.
  Answered 2026-12-28 (user): yes.
- [x] 2026-12-27 — Q-O: may the agent use an installed but unmapped skill
  without asking first? Recommend yes, after reading it and saying so;
  ask before storing it, or when it acts outside the repo. Against:
  reading can miss an outward step, and R31 puts the yes first. Blocks:
  AU32. Answered 2026-12-30 (user): yes. Built in H0C.
- [ ] 2026-12-27 — Q-P: no second skill for a gap until AU40 and AU41; the
  agent does the missing item itself? Recommend yes. Against: combining is
  a stated purpose, and waiting for evals has stalled it. Blocks: AU41.
- [ ] 2026-12-27 — Q-Q: drop the stored skill cards (CV3) and the scoring,
  sampling, shadow and replay of CV5? Recommend yes: a scan missed 9 of 18
  real outward actions in a hard sample, and 5 runs a side show a 90%
  against 50% gap about 12% of the time. Against: the user chose them on
  2026-12-19, and nothing else learns from real use. Blocks:
  `catalog-v2.md` T005, T007.
- [ ] 2026-12-27 — Q-R: suggest plugins nobody here has reviewed?
  Recommend yes, on request and labelled "read, not run, not reviewed".
  Against: the install line may fetch newer code than was read. Blocks:
  AU34.
- [ ] 2026-12-27 — Q-S: spend about USD 14 on AU40 once AU39 is done?
  Recommend yes. Against: three runs an arm only screen. Blocks: AU40.
- [x] 2026-12-27 — Q-T: keep starting by command, with the daily rules in
  the block (AU27)? Recommend yes, then measure. Against: without the
  command, nothing in this product picks a skill. Blocks: AU27.
  Answered 2026-12-28 (user): yes; measure after AU39.
- [x] 2026-12-19 — Q-A: target user. `SPEC.md` says everyone, beginners
  included (2026-12-10); the strategy audit says the product fits
  developers running two or more packs or vendors. Options: (a) keep
  everyone, with the lite mode and AU14 as the beginner path; (b)
  narrow to multi-pack developers; (c) decide after the wave 1 evals.
  Recommend (c): the evals show who it helps. Blocks: AU24.
  Answered 2026-12-22 (user): (c) decide after the next eval slice adds
  an adopt or start scenario; stays open until then.
  2026-12-23: the slice added it (ev16); numbers in "Eval slice 2
  verdicts".
  Answered 2026-12-23 (user): (b), narrow to developers who combine two
  or more packs or vendors; `SPEC.md` section 2 changed.
- [x] 2026-12-19 — Q-B: merge the size and risk tiers into one (excess
  audit) or keep two axes (scope vs stakes, as BMAD splits them)?
  Recommend keep two; `size-tier-v2.md` removes the overlap. Blocks:
  nothing now.
  Answered 2026-12-22 (user): keep two axes.
- [x] 2026-12-19 — Q-E (moved from the completed `halt-guard.md`):
  remember an approval? After the user approves a push of branch X,
  later pushes of the same branch in the next N minutes pass without a
  prompt. Options: (a) no, every HALT asks; (b) yes, same kind and same
  target only, 30 minutes; (c) decide after counting real asks for a
  week. Recommend (c); (b) grants the agent autonomy, so it is the
  user's call (P12). Blocks: nothing.
  Answered 2026-12-22 (user): (c) count real HALT asks for a week, then
  decide; stays open, revisit 2026-12-29. Count source:
  `.tientien/state/halt-asks.log` (one line per ask, from 2026-12-22).
  Count on 2026-12-28 (measured): 57 lines, 40 different asks; 17 are written
  twice (D30). Only 1 was a repeat push of the same branch within 30 minutes
  (measured). That speaks for (a).
  Answered 2026-12-28 (user): (a), every HALT asks.
- [x] 2026-12-21 — Q-F (harness improvement, R27; Gate 1): narrow
  ECC's gateguard in this repo instead of turning it off.
  - Baseline (measured 2026-12-21, 19 transcripts of this repo): 264 of
    2,069 tool calls (12.8%) denied by gateguard; by target: skill
    `.md` 75, `docs/plans/` 39, routine Bash 30, root docs 29,
    `tests/` 23, skill scripts and catalog 18, `.claude/` 12,
    destructive Bash 10, `docs/research|decisions` and
    `.tientien/state/` 6. Friction lines naming `catalog/bricks.yaml`:
    5 (2026-12-18 to 2026-12-21). The catalog note ("first touch one
    file per call") did not lower the rate.
  - Earliest gap: Environment (the gate asks "who imports this" of
    files nothing imports).
  - If `GATEGUARD_EXEMPT_GLOBS` exempts `docs/plans/**`,
    `docs/research/**`, `docs/decisions/**`, `.tientien/state/**` and
    `tests/**` in this repo's `.claude/settings.json` `env`, then
    first-touch denials drop by about 68 of 264 (26%) on the same work,
    because those paths stop being first-touch gated; `SPEC.md`,
    skills, scripts, settings and destructive Bash stay gated. With
    `GATEGUARD_METRICS=1` the gate logs every decision (it never
    changes one), which the eval slice reuses.
  - Removal condition: a friction line or review finding traces a bad
    edit to an exempted path, or the eval slice shows gateguard off
    and on equal on those paths (then turn it off there entirely).
  - Status: not applied — it removes a check, so it is the user's
    paste (`core/autonomy.md`); then `pending fresh rerun`.
  - Options: (a) apply as above; (b) as (a) without `tests/**`;
    (c) keep everything gated until the evals (backlog Q1 (c)).
    Recommend (a). Blocks: nothing.
  - Answered 2026-12-21 (user): (a). The user pastes the `env` block
    into `.claude/settings.json`; then a fresh-session rerun checks the
    denial count (status `pending fresh rerun`).
- [x] 2026-12-19 — Q-C: drop the S1–S21 IDs and keep the phrases?
  `doctor.py` checks a `work-types.md` row per S-ID, and the R49 matrix
  uses them. Recommend: decide in wave 4 after AU20. Blocks: AU22.
  Answered 2026-12-22 (user): decide in wave 4 after AU20; stays open.
  Answered 2026-12-22 (user, after AU20): keep S1–S21; they live in one
  table now and collide with no other id.
- [x] 2026-12-19 — Q-D: `LEARNING-PLAN.md` (982 lines, untracked) —
  (a) keep it untracked as your study notes; (b) commit it; (c) move it
  out of the repo. Recommend (a). Answered 2026-12-19 (user): (a), kept
  on the user's machine, listed in `.git/info/exclude`.

## Progress

- [x] Wave 1 opens when the user says go. Opened 2026-12-19 (user: "làm
  1 và 2"): step 0 pushed as PR #6; step 1 planned in `halt-guard.md`,
  waiting for its Gate 1.
- [x] D18 closed 2026-12-22: `evals/ev6`, 2 of 2 wrote the Spec and
  no code (USD 1.00); PRs #13 and #14 merged.
- [x] Q-E count source 2026-12-22: the halt guard appends one line per
  ask to `.tientien/state/halt-asks.log` (UTC time, kind, branch; never
  the command). This repo's `.claude/settings.json` runs the repo's
  hook, so the count starts with this branch. The log is personal
  (`.gitignore`); commit 57c0c4d had tracked it before that line landed,
  untracked again 2026-12-22.
- [x] Step 5 done 2026-12-22: `catalog-v2.md` first half, PR #16 merged,
  CI on `main` green.
- [x] Step 6 fixes done 2026-12-22 on `fix/core-text-fixes`: K3, K4,
  K5 (AU19); K1, K2, K6 wait for the evals.
- [x] Step 7 done 2026-12-22 on `feat/modes-v2`: M1 (AU10) and M3;
  M2, M4–M6 wait for the eval slice.
- [x] Step 7 closed 2026-12-22 on `chore/modes-v2-close`: T007 dogfood
  found D19 (M1 lines not read), two text fixes moved high risk 0 to 2
  of 3; accepted, plan in `docs/plans/completed/modes-v2.md`. M2, M4–M6
  join the next eval slice; D19 rides with AU15/AU17.
- [x] Step 8 baseline 2026-12-22: `evals/ev9`, `evals/ev10`, a0 and a1s at
  1.00, 0 of 6 a1s runs wrote a profile (init and interview skipped);
  AU13's premise refuted, question moved to `onboarding-v2.md` Q1.
- [x] Step 8 done 2026-12-22: `onboarding-v2.md` (completed), ev9–ev11 at
  1.00 with contract checks; DS3's index check waits for DS1.
- [x] Step 9 done 2026-12-22 on `feat/wave4-subtraction`: `SPEC.md` 827 →
  204 lines, section 6 in `docs/spec/`, one owner per table, prefixed
  plan ids, backlog folder; PV1, PV5, PV7.
- [x] Step 10 done 2026-12-23 on `feat/harness-improvement-v2`: friction
  kinds, tool-call metrics, k ≥ 3 per arm in R27; HI8 dropped for now.
- [x] Eval slice 2 run 2026-12-23 on `feat/eval-slice-2`: verdicts above;
  Q-A answered (b), Q-G (a): E6 removed; plan in `completed/`.
- [x] AU24 done 2026-12-23 on `feat/au24-host-brick`: host brick, D20
  fixed, ev18 k = 3 (Result in `completed/au24-strategy.md`).
- [x] Audit of 2026-12-27: waves 6–8 and Q-L to Q-T added;
  `audit-fixes.md` opened.
- [x] `audit-fixes.md` completed 2026-12-28: PR #27, then the guard review
  and its fixes for 0.7.0; D21–D25 opened.
- [x] 0.7.0 merged 2026-12-28 (PR #28, CI on `main` green). Q-M, Q-N and
  Q-T answered: no open question blocks wave 6.
- [x] AU26 merged 2026-12-28 (PR #30, CI on `main` green).
- [x] AU27 merged 2026-12-28 (PR #31, CI on `main` green).
- [x] Twelve public tips checked 2026-12-28 by four agents; section above.
- [x] AU28 merged 2026-12-28 (PR #32, CI on `main` green).
- [x] AU39 merged 2026-12-28 (PR #33, CI on `main` green). Numbers from
  before it do not compare with later ones.
- [x] AU29 merged 2026-12-28 (PR #34, CI on `main` green).
- [x] AU30 closed 2026-12-28 after six runs of `ev19`; D32 fixed.
- [x] 2026-12-29: reconciled open plans and research in the
  [host study](../backlog/host-coordination.md). Q-W answered and the
  four additions scheduled. No live runs.
- [x] 2026-12-30: host plan revised (H0B, H0C, four routes), D33 opened.
- [ ] Next: H0 in the [host plan](../backlog/host-coordination.md), run by
  the user on Codex. AU31 ([`done-checks.md`](../backlog/done-checks.md)) follows Early
  Access and waits for Gate 1. AU40 waits for its cost (Q-S). Later:
  an eval arm with the Agent tool and a higher per-run cap,
  so a built-in or pack review can start (it is also the brick arm
  catalog-v2 waits for); AU17's short tiers reference; HI8 revisit
  by 2027-01-23.

## Result

Written before the plan moves to the completed folder.
